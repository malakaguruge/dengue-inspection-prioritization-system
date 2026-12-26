
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import xarray as xr

from shapely.geometry import box

# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAINFALL_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "rainfall"
    / "imerg"
    / "3B-DAY.MS.MRG.3IMERG.20250101-S000000-E235959.V07B.nc4"
)

BOUNDARY_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "boundaries"
    / "gadm41_LKA_2.shp"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "rainfall"
    / "imerg"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. Load Badulla DS boundaries
# --------------------------------------------------

print("Loading Badulla DS boundaries...")

ds_boundaries = gpd.read_file(BOUNDARY_FILE)

badulla_ds = ds_boundaries[
    ds_boundaries["NAME_1"].str.casefold() == "badulla"
].copy()

badulla_ds = badulla_ds.to_crs("EPSG:4326")

# --------------------------------------------------
# 3. Extract IMERG rainfall pixels
# --------------------------------------------------

print("Loading IMERG rainfall data...")

with xr.open_dataset(RAINFALL_FILE) as ds:

    # Half a pixel of padding ensures boundary-intersecting
    # pixels are not excluded just because their centres
    # fall outside the district bounding box.

    minx, miny, maxx, maxy = badulla_ds.total_bounds

    rainfall = ds["precipitation"].sel(
        lon=slice(minx - 0.05, maxx + 0.05),
        lat=slice(miny - 0.05, maxy + 0.05)
    ).isel(time=0).transpose("lat", "lon").load()

    lats = rainfall["lat"].values
    lons = rainfall["lon"].values
    values = rainfall.values

# --------------------------------------------------
# 4. Create IMERG pixel polygons
# --------------------------------------------------

print("Creating IMERG pixel geometries...")

pixel_records = []

for row, latitude in enumerate(lats):
    for col, longitude in enumerate(lons):

        value = values[row, col]

        if not np.isfinite(value):
            continue

        pixel_geometry = box(
            longitude - 0.05,
            latitude - 0.05,
            longitude + 0.05,
            latitude + 0.05
        )

        pixel_records.append({
            "rainfall_mm_day": float(value),
            "geometry": pixel_geometry
        })

pixels = gpd.GeoDataFrame(
    pixel_records,
    geometry="geometry",
    crs="EPSG:4326"
)

# --------------------------------------------------
# 5. Project geometries for accurate area calculations
# --------------------------------------------------

# UTM Zone 44N is suitable for Badulla.

print("Projecting geometries to EPSG:32644...")

pixels = pixels.to_crs("EPSG:32644")
badulla_ds = badulla_ds.to_crs("EPSG:32644")

# --------------------------------------------------
# 6. Calculate area-weighted rainfall per DS division
# --------------------------------------------------

print("Calculating DS-level rainfall...")

results = []

for _, division in badulla_ds.iterrows():

    division_name = division["NAME_2"]
    division_geometry = division.geometry

    rainfall_values = []
    overlap_areas = []

    for _, pixel in pixels.iterrows():

        intersection = division_geometry.intersection(
            pixel.geometry
        )

        overlap_area = intersection.area

        if overlap_area > 0:
            rainfall_values.append(
                pixel["rainfall_mm_day"]
            )

            overlap_areas.append(overlap_area)

    if overlap_areas:

        weighted_mean = np.average(
            rainfall_values,
            weights=overlap_areas
        )

        median_rainfall = np.median(rainfall_values)

        results.append({
            "ds_division": division_name,
            "date": "2025-01-01",
            "area_weighted_mean_mm_day": weighted_mean,
            "median_mm_day": median_rainfall,
            "overlapping_pixel_count": len(overlap_areas)
        })

    else:

        results.append({
            "ds_division": division_name,
            "date": "2025-01-01",
            "area_weighted_mean_mm_day": np.nan,
            "median_mm_day": np.nan,
            "overlapping_pixel_count": 0
        })

# --------------------------------------------------
# 7. Display and save results
# --------------------------------------------------

results_df = pd.DataFrame(results)

results_df = results_df.sort_values("ds_division")

print("\nBADULLA DS-LEVEL RAINFALL RESULTS")
print("--------------------------------")

print(results_df.to_string(index=False))

print("\nSUMMARY")
print("-------")

print("Total DS divisions:", len(results_df))

print(
    "Divisions with rainfall estimates:",
    results_df["area_weighted_mean_mm_day"].notna().sum()
)

print(
    "Divisions without estimates:",
    results_df["area_weighted_mean_mm_day"].isna().sum()
)

# Save CSV
output_file = (
    OUTPUT_DIR
    / "badulla_ds_rainfall_2025-01-01.csv"
)

results_df.to_csv(output_file, index=False)

print("\nResults saved to:")
print(output_file)
