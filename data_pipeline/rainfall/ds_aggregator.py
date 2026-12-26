
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import xarray as xr

from shapely.geometry import box


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

BOUNDARY_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "boundaries"
    / "gadm41_LKA_2.shp"
)

TARGET_CRS = "EPSG:32644"

PIXEL_SIZE = 0.1
HALF_PIXEL = PIXEL_SIZE / 2


# --------------------------------------------------
# 2. Load Badulla DS Boundaries
# --------------------------------------------------

def load_badulla_ds_boundaries():

    if not BOUNDARY_FILE.exists():
        raise FileNotFoundError(
            f"Boundary file not found: {BOUNDARY_FILE}"
        )

    boundaries = gpd.read_file(BOUNDARY_FILE)

    badulla_ds = boundaries[
        boundaries["NAME_1"].str.casefold() == "badulla"
    ].copy()

    if badulla_ds.empty:
        raise ValueError("No Badulla DS boundaries found.")

    badulla_ds = badulla_ds.to_crs("EPSG:4326")

    return badulla_ds


# --------------------------------------------------
# 3. Extract IMERG Rainfall Data
# --------------------------------------------------

def extract_rainfall_pixels(dataset):

    badulla_ds = load_badulla_ds_boundaries()

    minx, miny, maxx, maxy = badulla_ds.total_bounds

    rainfall = dataset["precipitation"].sel(
        lon=slice(
            minx - HALF_PIXEL,
            maxx + HALF_PIXEL
        ),
        lat=slice(
            miny - HALF_PIXEL,
            maxy + HALF_PIXEL
        )
    ).isel(time=0).transpose("lat", "lon").load()

    lats = rainfall["lat"].values
    lons = rainfall["lon"].values
    values = rainfall.values

    pixel_records = []

    for row, latitude in enumerate(lats):

        for col, longitude in enumerate(lons):

            value = values[row, col]

            if not np.isfinite(value):
                continue

            pixel_geometry = box(
                longitude - HALF_PIXEL,
                latitude - HALF_PIXEL,
                longitude + HALF_PIXEL,
                latitude + HALF_PIXEL
            )

            pixel_records.append({
                "rainfall_mm_day": float(value),
                "geometry": pixel_geometry
            })

    if not pixel_records:
        raise ValueError(
            "No valid IMERG rainfall pixels found for Badulla."
        )

    pixels = gpd.GeoDataFrame(
        pixel_records,
        geometry="geometry",
        crs="EPSG:4326"
    )

    return pixels, badulla_ds


# --------------------------------------------------
# 4. Calculate DS-Level Rainfall
# --------------------------------------------------

def aggregate_ds_rainfall(dataset, date):

    badulla_ds = load_badulla_ds_boundaries()

    print(f"Processing rainfall for {date}...")

    pixels, badulla_ds = extract_rainfall_pixels(dataset)

    # Project to a metric CRS for area calculations.
    pixels = pixels.to_crs(TARGET_CRS)
    badulla_ds = badulla_ds.to_crs(TARGET_CRS)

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

            median_rainfall = np.median(
                rainfall_values
            )

        else:

            weighted_mean = np.nan
            median_rainfall = np.nan

        results.append({
            "ds_division": division_name,
            "date": date,
            "area_weighted_mean_mm_day": weighted_mean,
            "median_mm_day": median_rainfall,
            "overlapping_pixel_count": len(overlap_areas)
        })

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        "ds_division"
    ).reset_index(drop=True)

    return results_df
