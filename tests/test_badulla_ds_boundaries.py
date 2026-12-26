
from pathlib import Path
import geopandas as gpd

# --------------------------------------------------
# 1. Locate the GADM Level 2 shapefile
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

BOUNDARY_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "boundaries"
    / "gadm41_LKA_2.shp"
)

if not BOUNDARY_FILE.exists():
    raise FileNotFoundError(
        f"Boundary file not found: {BOUNDARY_FILE}"
    )

# --------------------------------------------------
# 2. Load DS division boundaries
# --------------------------------------------------

print("Loading DS division boundaries...")

ds_divisions = gpd.read_file(BOUNDARY_FILE)

print("\nAVAILABLE COLUMNS")
print("-----------------")
print(ds_divisions.columns.tolist())

# --------------------------------------------------
# 3. Filter Badulla District
# --------------------------------------------------

badulla_ds = ds_divisions[
    ds_divisions["NAME_1"].str.casefold() == "badulla"
].copy()

if badulla_ds.empty:
    raise ValueError("Badulla DS divisions were not found.")

# --------------------------------------------------
# 4. Display division information
# --------------------------------------------------

print("\nBADULLA DS DIVISIONS")
print("-------------------")

print("Total divisions:", len(badulla_ds))
print("CRS:", badulla_ds.crs)

print("\nDivision names:")

for index, name in enumerate(
    sorted(badulla_ds["NAME_2"].dropna().unique()),
    start=1
):
    print(f"{index:02d}. {name}")

print("\nGEOMETRY INFORMATION")
print("--------------------")

print("Geometry types:")
print(badulla_ds.geometry.geom_type.value_counts())

print("\nAll geometries valid:",
      badulla_ds.geometry.is_valid.all())

print("\nBoundary inspection completed!")
