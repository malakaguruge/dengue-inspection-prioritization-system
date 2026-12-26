
from time import perf_counter

import earthaccess
import requests
import xarray as xr


# ==================================================
# 1. CONFIGURATION
# ==================================================

TEST_DATE = "2025-01-01"

WEST, SOUTH, EAST, NORTH = 80.777, 6.542, 81.272, 7.625

BUFFER = 0.05


# ==================================================
# 2. AUTHENTICATION
# ==================================================

print("\nNASA IMERG Performance Test")
print("=" * 50)

start_total = perf_counter()

print("\nAuthenticating with NASA Earthdata...")

auth = earthaccess.login(strategy="interactive")

print("Authentication successful!")


# ==================================================
# 3. SEARCH FOR IMERG GRANULE
# ==================================================

print("\nSearching for IMERG granule...")

start_search = perf_counter()

granules = earthaccess.search_data(
    short_name="GPM_3IMERGDF",
    version="07",
    temporal=(TEST_DATE, TEST_DATE),
    count=1
)

search_time = perf_counter() - start_search

if not granules:
    raise RuntimeError("IMERG granule not found.")

print("Granule found!")
print(f"Search time: {search_time:.2f} seconds")


# ==================================================
# 4. GET OPeNDAP URL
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
    "https://", "dap4://", 1
)


# ==================================================
# 5. OPEN REMOTE DATASET
# ==================================================

print("\nOpening remote dataset...")

start_open = perf_counter()

session = requests.Session()

ds = xr.open_dataset(
    opendap_url,
    engine="pydap",
    session=session
)

open_time = perf_counter() - start_open

print("Remote dataset opened!")
print(f"Open time: {open_time:.2f} seconds")


# ==================================================
# 6. EXTRACT BADULLA REGION
# ==================================================

print("\nExtracting Badulla rainfall region...")

start_extract = perf_counter()

rainfall = ds["precipitation"].sel(
    lon=slice(WEST - BUFFER, EAST + BUFFER),
    lat=slice(SOUTH - BUFFER, NORTH + BUFFER)
)

rainfall = rainfall.isel(time=0).transpose("lat", "lon")

extract_time = perf_counter() - start_extract

print("Regional selection completed!")
print(f"Selection time: {extract_time:.2f} seconds")


# ==================================================
# 7. LOAD DATA INTO MEMORY
# ==================================================

print("\nLoading regional rainfall values...")

start_load = perf_counter()

rainfall = rainfall.load()

load_time = perf_counter() - start_load

print("Regional data loaded!")

print("Subset shape:", rainfall.shape)
print("Rainfall units:", rainfall.attrs.get("units"))
print("Mean rainfall:", float(rainfall.mean().values))

print(f"Load time: {load_time:.2f} seconds")


# ==================================================
# 8. PERFORMANCE SUMMARY
# ==================================================

total_time = perf_counter() - start_total

print("\nPERFORMANCE SUMMARY")
print("=" * 50)

print(f"Search time:       {search_time:.2f} seconds")
print(f"Remote open time:  {open_time:.2f} seconds")
print(f"Selection time:    {extract_time:.2f} seconds")
print(f"Data load time:    {load_time:.2f} seconds")
print("-" * 50)
print(f"Total elapsed:     {total_time:.2f} seconds")

ds.close()

print("\nPerformance test completed!")
