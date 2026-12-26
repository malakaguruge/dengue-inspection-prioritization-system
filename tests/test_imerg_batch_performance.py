
from time import perf_counter

import earthaccess
import requests
import xarray as xr


# ==================================================
# 1. CONFIGURATION
# ==================================================

START_DATE = "2025-01-01"
END_DATE = "2025-01-07"

WEST, SOUTH, EAST, NORTH = 80.777, 6.542, 81.272, 7.625
BUFFER = 0.05

VARIABLE = "precipitation"


# ==================================================
# 2. AUTHENTICATION
# ==================================================

print("\nIMERG Seven-Day Performance Test")
print("=" * 55)

print("\nAuthenticating with NASA Earthdata...")

earthaccess.login(strategy="interactive")

print("Authentication successful!")


# ==================================================
# 3. SEARCH FOR SEVEN DAILY GRANULES
# ==================================================

print("\nSearching for IMERG granules...")

start_search = perf_counter()

granules = earthaccess.search_data(
    short_name="GPM_3IMERGDF",
    version="07",
    temporal=(START_DATE, END_DATE),
    count=10
)

search_time = perf_counter() - start_search

print("Granules found:", len(granules))
print(f"Search time: {search_time:.2f} seconds")

if len(granules) != 7:
    raise RuntimeError(
        f"Expected 7 granules, but found {len(granules)}. "
        "Check data availability before proceeding."
    )


# ==================================================
# 4. CREATE ONE REUSABLE HTTP SESSION
# ==================================================

session = requests.Session()

print("\nHTTP session created.")


# ==================================================
# 5. PROCESS EACH DAILY GRANULE
# ==================================================

daily_results = []

total_open_time = 0
total_load_time = 0

batch_start = perf_counter()

for index, granule in enumerate(granules, start=1):

    print("\n" + "-" * 55)
    print(f"Processing granule {index}/7")

    date_start = perf_counter()

    # Retrieve OPeNDAP URL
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

    # Open remote dataset
    open_start = perf_counter()

    ds = xr.open_dataset(
        opendap_url,
        engine="pydap",
        session=session
    )

    open_time = perf_counter() - open_start
    total_open_time += open_time

    try:
        # Select Badulla region
        rainfall = ds[VARIABLE].sel(
            lon=slice(WEST - BUFFER, EAST + BUFFER),
            lat=slice(SOUTH - BUFFER, NORTH + BUFFER)
        )

        rainfall = (
            rainfall
            .isel(time=0)
            .transpose("lat", "lon")
        )

        # Load regional data into memory
        load_start = perf_counter()

        rainfall = rainfall.load()

        load_time = perf_counter() - load_start
        total_load_time += load_time

        mean_rainfall = float(rainfall.mean().values)

        daily_results.append({
            "date": str(rainfall["lat"].attrs.get("date", index)),
            "mean_rainfall": mean_rainfall,
            "open_time": open_time,
            "load_time": load_time
        })

        date_total = perf_counter() - date_start

        print("Subset shape:", rainfall.shape)
        print("Mean rainfall:", mean_rainfall, "mm/day")
        print(f"Remote open: {open_time:.2f} seconds")
        print(f"Data loading: {load_time:.2f} seconds")
        print(f"Date processing: {date_total:.2f} seconds")

    finally:
        ds.close()


# ==================================================
# 6. PERFORMANCE SUMMARY
# ==================================================

batch_time = perf_counter() - batch_start

print("\n" + "=" * 55)
print("SEVEN-DAY PERFORMANCE SUMMARY")
print("=" * 55)

print("Granules processed:", len(daily_results))
print(f"Search time: {search_time:.2f} seconds")
print(f"Total remote open time: {total_open_time:.2f} seconds")
print(f"Total data loading time: {total_load_time:.2f} seconds")
print(f"Batch processing time: {batch_time:.2f} seconds")

print(
    "Average processing time per day:",
    f"{batch_time / len(daily_results):.2f} seconds"
)

print("\nDaily rainfall results:")

for index, result in enumerate(daily_results, start=1):
    print(
        f"Day {index}: "
        f"{result['mean_rainfall']:.3f} mm/day"
    )

session.close()

print("\nSeven-day performance test completed!")
