
import re
import time
import requests
import earthaccess
import xarray as xr
import numpy as np

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

START_DATE = "2025-01-01"
END_DATE = "2025-01-30"

MAX_WORKERS = 3

WEST, SOUTH, EAST, NORTH = 80.777, 6.542, 81.272, 7.625
BUFFER = 0.05


# --------------------------------------------------
# 2. Generate Expected Dates
# --------------------------------------------------

start = datetime.strptime(START_DATE, "%Y-%m-%d")
end = datetime.strptime(END_DATE, "%Y-%m-%d")

expected_dates = {
    (start + timedelta(days=i)).strftime("%Y%m%d")
    for i in range((end - start).days + 1)
}

print("=" * 65)
print("IMERG 30-DAY RELIABILITY AND PERFORMANCE TEST")
print("=" * 65)

print(f"Period: {START_DATE} to {END_DATE}")
print(f"Expected daily granules: {len(expected_dates)}")
print(f"Concurrent workers: {MAX_WORKERS}")


# --------------------------------------------------
# 3. NASA Earthdata Authentication
# --------------------------------------------------

print("\nLogging in to NASA Earthdata...")

earthaccess.login(strategy="interactive")


# --------------------------------------------------
# 4. Search for IMERG Granules
# --------------------------------------------------

print("\nSearching for IMERG granules...")

search_start = time.perf_counter()

granules = earthaccess.search_data(
    short_name="GPM_3IMERGDF",
    version="07",
    temporal=(START_DATE, END_DATE),
    count=100
)

search_time = time.perf_counter() - search_start

print(f"Granules found: {len(granules)}")
print(f"Search time: {search_time:.2f} seconds")

# Extract dates and validate search results.
granule_by_date = {}

for granule in granules:

    links = [
        link["URL"]
        for link in granule.get("umm", {}).get("RelatedUrls", [])
        if link.get("Type") == "USE SERVICE API"
        and link.get("Subtype") == "OPENDAP DATA"
    ]

    if not links:
        print("WARNING: Granule without OPeNDAP URL skipped.")
        continue

    match = re.search(r"3IMERG\.(\d{8})-", links[0])

    if not match:
        print("WARNING: Could not extract granule date.")
        continue

    date = match.group(1)

    if date in granule_by_date:
        raise RuntimeError(f"Duplicate granule date found: {date}")

    granule_by_date[date] = granule


found_dates = set(granule_by_date)

missing_search_dates = sorted(expected_dates - found_dates)
unexpected_dates = sorted(found_dates - expected_dates)

print(f"Unique dates found: {len(found_dates)}")
print(f"Missing dates: {missing_search_dates}")
print(f"Unexpected dates: {unexpected_dates}")

if missing_search_dates or unexpected_dates:
    raise RuntimeError(
        "Search results do not match the expected 30-day period."
    )


# --------------------------------------------------
# 5. Process One Daily Granule
# --------------------------------------------------

def process_granule(granule):

    opendap_links = [
        link["URL"]
        for link in granule.get("umm", {}).get("RelatedUrls", [])
        if link.get("Type") == "USE SERVICE API"
        and link.get("Subtype") == "OPENDAP DATA"
    ]

    opendap_url = opendap_links[0].replace(
        "https://", "dap4://", 1
    )

    match = re.search(r"3IMERG\.(\d{8})-", opendap_url)
    date = match.group(1)

    # Independent session for each worker.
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

        # Select Badulla region.
        rainfall = dataset["precipitation"].sel(
            lon=slice(WEST - BUFFER, EAST + BUFFER),
            lat=slice(SOUTH - BUFFER, NORTH + BUFFER)
        )

        rainfall = rainfall.isel(time=0).transpose("lat", "lon")

        # Load selected data.
        load_start = time.perf_counter()

        rainfall_values = rainfall.load().values

        load_time = time.perf_counter() - load_start

        # Basic data validation.
        if rainfall_values.shape != (12, 6):
            raise ValueError(
                f"Unexpected array shape for {date}: "
                f"{rainfall_values.shape}"
            )

        if not np.isfinite(rainfall_values).any():
            raise ValueError(f"No valid rainfall values for {date}")

        return {
            "date": date,
            "shape": rainfall_values.shape,
            "mean": float(np.nanmean(rainfall_values)),
            "valid_cells": int(np.isfinite(rainfall_values).sum()),
            "open_time": open_time,
            "load_time": load_time,
            "total_time": open_time + load_time
        }

    finally:

        if dataset is not None:
            dataset.close()

        session.close()


# --------------------------------------------------
# 6. Run Parallel Processing
# --------------------------------------------------

print("\nStarting 30-day parallel processing...")

benchmark_start = time.perf_counter()

results = []
failures = []

with ThreadPoolExecutor(
    max_workers=MAX_WORKERS,
    thread_name_prefix="IMERG"
) as executor:

    future_to_date = {
        executor.submit(
            process_granule,
            granule
        ): date
        for date, granule in granule_by_date.items()
    }

    for future in as_completed(future_to_date):

        expected_date = future_to_date[future]

        try:

            result = future.result()
            results.append(result)

            print(
                f"SUCCESS: {result['date']} | "
                f"Shape: {result['shape']} | "
                f"Mean: {result['mean']:.4f} mm/day"
            )

        except Exception as error:

            failures.append({
                "date": expected_date,
                "error": str(error)
            })

            print(
                f"FAILED: {expected_date} | {error}"
            )


benchmark_time = time.perf_counter() - benchmark_start


# --------------------------------------------------
# 7. Validate Processed Dates
# --------------------------------------------------

processed_dates = [result["date"] for result in results]

duplicate_dates = sorted({
    date for date in processed_dates
    if processed_dates.count(date) > 1
})

processed_date_set = set(processed_dates)

missing_processed_dates = sorted(
    expected_dates - processed_date_set
)

unexpected_processed_dates = sorted(
    processed_date_set - expected_dates
)


# --------------------------------------------------
# 8. Performance Summary
# --------------------------------------------------

print("\n" + "=" * 65)
print("30-DAY PERFORMANCE SUMMARY")
print("=" * 65)

print(f"Expected days: {len(expected_dates)}")
print(f"Successfully processed: {len(results)}")
print(f"Failed days: {len(failures)}")
print(f"Duplicate dates: {duplicate_dates}")
print(f"Missing processed dates: {missing_processed_dates}")
print(f"Unexpected processed dates: {unexpected_processed_dates}")

if results:

    average_time = np.mean([
        result["total_time"] for result in results
    ])

    print(f"\nTotal elapsed time: {benchmark_time:.2f} seconds")
    print(f"Average per-day task time: {average_time:.2f} seconds")
    print(f"Workers: {MAX_WORKERS}")

print("\nFailed dates:")

for failure in failures:
    print(f"{failure['date']}: {failure['error']}")

print("\n" + "=" * 65)

if (
    len(results) == len(expected_dates)
    and not failures
    and not duplicate_dates
    and not missing_processed_dates
    and not unexpected_processed_dates
):
    print("RESULT: ALL 30 DAYS PROCESSED SUCCESSFULLY")
else:
    print("RESULT: VALIDATION FAILED — REVIEW THE DETAILS ABOVE")

print("=" * 65)
