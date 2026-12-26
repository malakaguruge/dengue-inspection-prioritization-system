
from pathlib import Path
import xarray as xr
import numpy as np

# --------------------------------------------------
# 1. Locate the IMERG file
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "rainfall"
    / "imerg"
    / "3B-DAY.MS.MRG.3IMERG.20250101-S000000-E235959.V07B.nc4"
)

# --------------------------------------------------
# 2. Define Badulla geographical boundaries
# --------------------------------------------------

WEST = 80.777
SOUTH = 6.542
EAST = 81.272
NORTH = 7.625

# --------------------------------------------------
# 3. Open the IMERG dataset
# --------------------------------------------------

print("Opening IMERG dataset...")

with xr.open_dataset(DATA_FILE) as ds:

    # Extract precipitation over Badulla's bounding box
    rainfall = ds["precipitation"].sel(
        lon=slice(WEST, EAST),
        lat=slice(SOUTH, NORTH)
    ).squeeze()

    # Load the selected data into memory
    rainfall = rainfall.load()

    # --------------------------------------------------
    # 4. Display spatial information
    # --------------------------------------------------

    print("\nBADULLA RAINFALL SUBSET")
    print("----------------------")

    print("Shape:", rainfall.shape)
    print("Latitude range:",
          float(rainfall.lat.min()),
          "to",
          float(rainfall.lat.max()))

    print("Longitude range:",
          float(rainfall.lon.min()),
          "to",
          float(rainfall.lon.max()))

    print("Rainfall unit:", rainfall.attrs.get("units"))

    # --------------------------------------------------
    # 5. Calculate basic rainfall statistics
    # --------------------------------------------------

    values = rainfall.values

    valid_values = values[np.isfinite(values)]

    print("\nRAINFALL STATISTICS")
    print("-------------------")

    print("Total pixels:", values.size)
    print("Valid pixels:", valid_values.size)
    print("Missing pixels:", values.size - valid_values.size)

    if valid_values.size > 0:
        print("Minimum rainfall:", float(valid_values.min()), "mm/day")
        print("Maximum rainfall:", float(valid_values.max()), "mm/day")
        print("Mean rainfall:", float(valid_values.mean()), "mm/day")
        print("Median rainfall:", float(np.median(valid_values)), "mm/day")

print("\nBadulla subset inspection completed!")
