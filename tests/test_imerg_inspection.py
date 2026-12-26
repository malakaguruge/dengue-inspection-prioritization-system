
from pathlib import Path
import xarray as xr

# Locate the downloaded IMERG file
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "rainfall"
    / "imerg"
    / "3B-DAY.MS.MRG.3IMERG.20250101-S000000-E235959.V07B.nc4"
)

# Verify file availability
if not DATA_FILE.exists():
    raise FileNotFoundError(f"IMERG file not found: {DATA_FILE}")

print("Opening IMERG dataset...")

# Open the NetCDF file
with xr.open_dataset(DATA_FILE) as ds:

    print("\nDATASET INFORMATION")
    print("-------------------")
    print(ds)

    print("\nDIMENSIONS")
    print("----------")
    print(ds.dims)

    print("\nCOORDINATES")
    print("-----------")
    print(list(ds.coords))

    print("\nDATA VARIABLES")
    print("--------------")
    print(list(ds.data_vars))

    print("\nVARIABLE DETAILS")
    print("----------------")

    for variable in ds.data_vars:
        print(f"\nVariable: {variable}")
        print("Dimensions:", ds[variable].dims)
        print("Shape:", ds[variable].shape)
        print("Attributes:", ds[variable].attrs)

print("\nInspection completed!")
