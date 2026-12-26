
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DAILY_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "rainfall"
    / "imerg"
    / "daily"
)

files = sorted(DAILY_DIR.glob("badulla_ds_rainfall_*.csv"))

print("=" * 60)
print("DAILY IMERG OUTPUT VALIDATION")
print("=" * 60)

print("CSV files found:", len(files))

assert len(files) == 7, "Expected exactly 7 daily CSV files."

expected_columns = [
    "ds_division",
    "date",
    "area_weighted_mean_mm_day",
    "median_mm_day",
    "overlapping_pixel_count"
]

all_valid = True

for file in files:

    df = pd.read_csv(file)

    expected_date = file.stem.replace(
        "badulla_ds_rainfall_", ""
    )

    expected_date = (
        f"{expected_date[:4]}-"
        f"{expected_date[4:6]}-"
        f"{expected_date[6:]}"
    )

    valid = True

    if list(df.columns) != expected_columns:
        valid = False

    if len(df) != 15:
        valid = False

    if df["ds_division"].nunique() != 15:
        valid = False

    if not df["date"].astype(str).eq(expected_date).all():
        valid = False

    if df["area_weighted_mean_mm_day"].isna().any():
        valid = False

    if df["median_mm_day"].isna().any():
        valid = False

    if valid:
        print(f"PASS: {file.name} | 15 divisions")
    else:
        print(f"FAIL: {file.name}")
        all_valid = False

print("\n" + "=" * 60)

if all_valid:
    print("ALL DAILY OUTPUT FILES VALIDATED SUCCESSFULLY")
else:
    print("VALIDATION FAILED")

print("=" * 60)

assert all_valid, "One or more daily files failed validation."
