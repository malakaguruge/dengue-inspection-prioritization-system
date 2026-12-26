
from pathlib import Path

import xarray as xr

from data_pipeline.rainfall.ds_aggregator import (
    aggregate_ds_rainfall
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAINFALL_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "rainfall"
    / "imerg"
    / "3B-DAY.MS.MRG.3IMERG.20250101-S000000-E235959.V07B.nc4"
)


print("Testing reusable DS rainfall aggregator...")

with xr.open_dataset(RAINFALL_FILE) as dataset:

    results = aggregate_ds_rainfall(
        dataset,
        date="2025-01-01"
    )

print("\nAGGREGATION RESULTS")
print(results.to_string(index=False))

print("\nVALIDATION")
print("Total divisions:", len(results))

print(
    "Divisions with estimates:",
    results["area_weighted_mean_mm_day"].notna().sum()
)

print(
    "Divisions without estimates:",
    results["area_weighted_mean_mm_day"].isna().sum()
)

assert len(results) == 15, "Expected 15 DS divisions."

assert (
    results["area_weighted_mean_mm_day"].notna().sum() == 15
), "Some DS divisions have missing rainfall estimates."

print("\nTEST PASSED")
