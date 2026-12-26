
import re
import time
import requests
import earthaccess
import xarray as xr
import numpy as np

from concurrent.futures import ThreadPoolExecutor, as_completed


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

START_DATE = "2025-01-01"
END_DATE = "2025-01-07"

MAX_WORKERS = 3

WEST, SOUTH, EAST, NORTH = 80.777, 6.542, 81.272, 7.625
BUFFER = 0.05


# --------------------------------------------------
# 2. NASA Earthdata Authentication
# --------------------------------------------------

print("Logging in to NASA Earthdata...")

earthaccess.login(strategy="interactive")


# --------------------------------------------------
# 3. Search for IMERG Daily Granules
# --------------------------------------------------

print("\nSearching for IMERG granules...")

search_start = time.perf_counter()

granules = earthaccess.search_data(
    short_name="GPM_3IMERGDF",
    version="07",
    temporal=(START_DATE, END_DATE),
    count=10
)

search_time = time.perf_counter() - search_start

print(f"Granules found: {len(granules)}")
print(f"Search time: {search_time:.2f} seconds")

if len(granules) != 7:
    raise RuntimeError(
        f"Expected 7 daily granules, but found {len(granules)}."
    )


# --------------------------------------------------
# 4. Process One Granule
# --------------------------------------------------

def process_granule(granule):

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

    # Extract the date from the granule filename.
    match = re.search(r"3IMERG\.(\d{8})-", opendap_url)

    if not match:
        raise RuntimeError("Could not extract date from granule URL.")

    date = match.group(1)

    # Each worker gets its own HTTP session.
    session = requests.Session()

    dataset = None

    try:
        # Open remote dataset.
        open_start = time.perf_counter()

        dataset = xr.open_dataset(
            opendap_url,
            engine="pydap",
            session=session
        )

        open_time = time.perf_counter() - open_start

        # Select the Badulla region.
        selection_start = time.perf_counter()

        rainfall = dataset["precipitation"].sel(
            lon=slice(WEST - BUFFER, EAST + BUFFER),
            lat=slice(SOUTH - BUFFER, NORTH + BUFFER)
        )

        rainfall = rainfall.isel(time=0).transpose("lat", "lon")

        selection_time = time.perf_counter() - selection_start

        # Download only the selected regional data.
        load_start = time.perf_counter()

        rainfall_values = rainfall.load().values

        load_time = time.perf_counter() - load_start

        return {
            "date": date,
            "shape": rainfall_values.shape,
            "mean": float(np.nanmean(rainfall_values)),
            "open_time": open_time,
            "selection_time": selection_time,
            "load_time": load_time,
            "total_time": open_time + selection_time + load_time
        }

    finally:
        if dataset is not None:
            dataset.close()

        session.close()


# --------------------------------------------------
# 5. Run Parallel Benchmark
# --------------------------------------------------

print(f"\nStarting parallel processing...")
print(f"Maximum concurrent workers: {MAX_WORKERS}")

benchmark_start = time.perf_counter()

results = []

with ThreadPoolExecutor(
    max_workers=MAX_WORKERS,
    thread_name_prefix="IMERG"
) as executor:

    futures = [
        executor.submit(process_granule, granule)
        for granule in granules
    ]

    for future in as_completed(futures):
        result = future.result()
        results.append(result)

        print(
            f"Completed {result['date']} | "
            f"Shape: {result['shape']} | "
            f"Mean: {result['mean']:.4f} mm/day"
        )

benchmark_time = time.perf_counter() - benchmark_start


# --------------------------------------------------
# 6. Display Results
# --------------------------------------------------

results.sort(key=lambda item: item["date"])

print("\n" + "=" * 65)
print("PARALLEL IMERG PERFORMANCE RESULTS")
print("=" * 65)

for result in results:

    print(f"\nDate: {result['date']}")
    print(f"  Open time:      {result['open_time']:.2f} sec")
    print(f"  Selection time: {result['selection_time']:.2f} sec")
    print(f"  Load time:      {result['load_time']:.2f} sec")
    print(f"  Total time:     {result['total_time']:.2f} sec")

average_time = np.mean([
    result["total_time"] for result in results
])

print("\n" + "-" * 65)
print(f"Total benchmark time: {benchmark_time:.2f} seconds")
print(f"Average per-day processing time: {average_time:.2f} seconds")
print(f"Workers used: {MAX_WORKERS}")
print(f"Successfully processed: {len(results)}/7 days")
print("-" * 65)
