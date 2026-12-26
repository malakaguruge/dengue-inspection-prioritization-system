
from pathlib import Path

import geopandas as gpd


# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Boundary dataset
BOUNDARY_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "boundaries"
    / "gadm41_LKA_1.shp"
)


def load_district_boundary(
    district_name: str = "Badulla",
) -> gpd.GeoDataFrame:
    """
    Load the geographical boundary of a selected Sri Lankan district.

    Parameters
    ----------
    district_name : str
        Name of the district to retrieve.

    Returns
    -------
    geopandas.GeoDataFrame
        Selected district boundary in EPSG:4326.
    """

    if not BOUNDARY_FILE.exists():
        raise FileNotFoundError(
            f"Boundary file not found: {BOUNDARY_FILE}"
        )

    districts = gpd.read_file(BOUNDARY_FILE)

    if "NAME_1" not in districts.columns:
        raise ValueError(
            "Expected district column 'NAME_1' was not found."
        )

    selected = districts[
        districts["NAME_1"].str.casefold()
        == district_name.casefold()
    ].copy()

    if selected.empty:
        raise ValueError(
            f"District '{district_name}' was not found."
        )

    # Ensure geographic coordinate system
    selected = selected.to_crs("EPSG:4326")

    return selected
