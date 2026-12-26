
from pathlib import Path
import earthaccess

# --------------------------------------------------
# 1. Authenticate with NASA Earthdata
# --------------------------------------------------

auth = earthaccess.login(strategy="interactive")

print("\nNASA Earthdata authentication completed!")

# --------------------------------------------------
# 2. Define Badulla geographical boundaries
# --------------------------------------------------

badulla_bbox = (80.777, 6.542, 81.272, 7.625)

# --------------------------------------------------
# 3. Search for the IMERG daily rainfall file
# --------------------------------------------------

print("\nSearching for IMERG data...")

granules = earthaccess.search_data(
    short_name="GPM_3IMERGDF",
    version="07",
    temporal=("2025-01-01", "2025-01-01"),
    bounding_box=badulla_bbox,
    count=10
)

print("Granules found:", len(granules))

# --------------------------------------------------
# 4. Define the output directory
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "rainfall"
    / "imerg"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 5. Download the selected granule
# --------------------------------------------------

if granules:

    print("\nDownloading IMERG data...")

    downloaded_files = earthaccess.download(
        granules,
        local_path=str(OUTPUT_DIR)
    )

    print("\nDownload completed!")

    for file_path in downloaded_files:
        file_path = Path(file_path)

        print("Saved file:", file_path)

        file_size = file_path.stat().st_size / (1024 * 1024)

        print("File size:", round(file_size, 2), "MB")

else:
    print("\nNo IMERG granules found.")
