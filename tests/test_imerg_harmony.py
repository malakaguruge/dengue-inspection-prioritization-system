
from pathlib import Path

import earthaccess
import numpy as np
import requests
import xarray as xr


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOCAL_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "rainfall"
    / "imerg"
    / "3B-DAY.MS.MRG.3IMERG.20250101-S000000-E235959.V07B.nc4"
)

# Badulla District bounding coordinates
WEST, SOUTH, EAST, NORTH = 80.777, 6.542, 81.272, 7.625

# IMERG grid-cell expansion (0.05 degrees)
BUFFER = 0.05

TEST_DATE = "2025-01-01"


# ==================================================
# 2. NASA EARTHDATA AUTHENTICATION
# ==================================================

print("\nAuthenticating with NASA Earthdata...")

auth = earthaccess.login(strategy="interactive")

print("Authentication completed!")


# ==================================================
# 3. SEARCH FOR IMERG DAILY GRANULE
# ==================================================

print("\nSearching for IMERG data...")

granules = earthaccess.search_data(
    short_name="GPM_3IMERGDF",
    version="07",
    temporal=(TEST_DATE, TEST_DATE),
    count=1
)

if not granules:
    raise RuntimeError("IMERG granule not found.")

print("IMERG granule found!")


# ==================================================
# 4. RETRIEVE OPeNDAP URL
# ==================================================

granule = granules[0]

opendap_links = [
    link["URL"]
    for link in granule.get("umm", {}).get("RelatedUrls", [])
    if link.get("Type") == "USE SERVICE API"
    and link.get("Subtype") == "OPENDAP DATA"
]

if not opendap_links:
    raise RuntimeError("OPeNDAP URL not found.")

opendap_url = opendap_links[0].replace(
    "https://",
    "dap4://",
    1
)

print("\nOPeNDAP URL found!")


# ==================================================
# 5. OPEN REMOTE IMERG DATASET
# ==================================================

print("\nConnecting to NASA IMERG using DAP4...")

session = requests.Session()

ds = xr.open_dataset(
    opendap_url,
    engine="pydap",
    session=session
)

print("\nRemote dataset opened successfully!")
print(ds)


# ==================================================
# 6. EXTRACT BADULLA RAINFALL SUBSET
# ==================================================

print("\nExtracting Badulla rainfall region...")

rainfall = ds["precipitation"].sel(
    lon=slice(
        WEST - BUFFER,
        EAST + BUFFER
    ),
    lat=slice(
        SOUTH - BUFFER,
        NORTH + BUFFER
    )
)

# Select the daily observation and load the subset
rainfall = (
    rainfall
    .isel(time=0)
    .transpose("lat", "lon")
    .load()
)

print("\nRegional extraction successful!")

print("Date:", TEST_DATE)
print("Subset shape:", rainfall.shape)
print("Rainfall units:", rainfall.attrs.get("units"))
print("Minimum:", float(rainfall.min().values))
print("Maximum:", float(rainfall.max().values))
print("Mean:", float(rainfall.mean().values))


# ==================================================
# 7. VALIDATE LOCAL DATA FILE
# ==================================================

print("\nChecking local IMERG file...")

if not LOCAL_FILE.exists():
    ds.close()
    raise FileNotFoundError(
        f"Local IMERG file not found: {LOCAL_FILE}"
    )

print("Local file found:", LOCAL_FILE.name)

local_ds = xr.open_dataset(LOCAL_FILE)

local_rainfall = local_ds["precipitation"].sel(
    lon=slice(
        WEST - BUFFER,
        EAST + BUFFER
    ),
    lat=slice(
        SOUTH - BUFFER,
        NORTH + BUFFER
    )
)

local_rainfall = (
    local_rainfall
    .isel(time=0)
    .transpose("lat", "lon")
    .load()
)


# ==================================================
# 8. COMPARE REMOTE AND LOCAL DATA
# ==================================================

print("\nREMOTE VS LOCAL VALIDATION")
print("=" * 50)

remote_values = rainfall.values
local_values = local_rainfall.values

print("Remote shape:", remote_values.shape)
print("Local shape:", local_values.shape)

if remote_values.shape != local_values.shape:

    print("\nERROR: Dataset shapes do not match!")

else:

    difference = np.abs(
        remote_values - local_values
    )

    maximum_difference = np.nanmax(difference)

    arrays_identical = np.allclose(
        remote_values,
        local_values,
        equal_nan=True
    )

    print(
        "Maximum absolute difference:",
        maximum_difference
    )

    print(
        "Arrays identical:",
        arrays_identical
    )

    if arrays_identical:
        print("\nSUCCESS: Remote and local rainfall values match!")

    else:
        print("\nWARNING: Differences detected. Investigate before proceeding.")


# ==================================================
# 9. CLOSE DATASETS
# ==================================================

local_ds.close()
ds.close()

print("\nAll datasets closed.")
print("Validation process completed!")
