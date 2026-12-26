
import re
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import earthaccess
import numpy as np
import pandas as pd
import requests
import xarray as xr

from data_pipeline.rainfall.ds_aggregator import (
    aggregate_ds_rainfall
)

from data_pipeline.rainfall.manifest_manager import (
    MANIFEST_FILE,
    generate_expected_dates,
    initialize_manifest,
    update_manifest,
    validate_date_coverage
)


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "rainfall"
    / "imerg"
    / "daily"
)

START_DATE = "2025-04-01"
END_DATE = "2025-09-30"

MAX_WORKERS = 3
MAX_RETRIES = 3

COLLECTION = "GPM_3IMERGDF"
VERSION = "07"


# --------------------------------------------------
# 2. Extract Granule Information
# --------------------------------------------------

def extract_granule_info(granule):

    links = [
        link["URL"]
        for link in granule.get("umm", {}).get("RelatedUrls", [])
        if link.get("Type") == "USE SERVICE API"
        and link.get("Subtype") == "OPENDAP DATA"
    ]

    if not links:
        raise ValueError(
            "OPeNDAP URL not found."
        )

    original_url = links[0]

    match = re.search(
        r"3IMERG\.(\d{8})-",
        original_url
    )

    if not match:
        raise ValueError(
            "Could not extract granule date."
        )

    date = match.group(1)

    opendap_url = original_url.replace(
        "https://",
        "dap4://",
        1
    )

    return date, opendap_url


# --------------------------------------------------
# 3. Validate Existing Daily CSV
# --------------------------------------------------

def is_valid_output(date):

    output_file = (
        OUTPUT_DIR
        / f"badulla_ds_rainfall_{date}.csv"
    )

    if not output_file.exists():
        return False

    try:

        df = pd.read_csv(output_file)

        expected_date = (
            f"{date[:4]}-{date[4:6]}-{date[6:]}"
        )

        required_columns = [
            "ds_division",
            "date",
            "area_weighted_mean_mm_day",
            "median_mm_day",
            "overlapping_pixel_count"
        ]

        if list(df.columns) != required_columns:
            return False

        if len(df) != 15:
            return False

        if df["ds_division"].nunique() != 15:
            return False

        if not df["date"].astype(str).eq(expected_date).all():
            return False

        # Ensure rainfall values are numeric and finite.
        for column in [
            "area_weighted_mean_mm_day",
            "median_mm_day"
        ]:

            values = pd.to_numeric(
                df[column],
                errors="coerce"
            )

            if values.isna().any():
                return False

            if not np.isfinite(values).all():
                return False

        # Each division must have at least one overlapping pixel.
        pixel_counts = pd.to_numeric(
            df["overlapping_pixel_count"],
            errors="coerce"
        )

        if pixel_counts.isna().any():
            return False

        if (pixel_counts <= 0).any():
            return False

        return True

    except Exception:
        return False


# --------------------------------------------------
# 4. Process One Daily Granule
# --------------------------------------------------

def process_granule(granule):

    date, opendap_url = extract_granule_info(granule)

    formatted_date = (
        f"{date[:4]}-{date[4:6]}-{date[6:]}"
    )

    output_file = (
        OUTPUT_DIR
        / f"badulla_ds_rainfall_{date}.csv"
    )

    # --------------------------------------------------
    # Skip Existing Valid Output
    # --------------------------------------------------

    if is_valid_output(date):

        update_manifest(
            date=date,
            status="SUCCESS",
            output_file=output_file,
            increment_attempt=False
        )

        return {
            "date": date,
            "status": "SKIPPED",
            "message": "Existing output is valid."
        }

    last_error = None

    # --------------------------------------------------
    # Retry Processing
    # --------------------------------------------------

    for attempt in range(1, MAX_RETRIES + 1):

        # Record a real processing attempt.
        update_manifest(
            date=date,
            status="PROCESSING",
            increment_attempt=True
        )

        session = requests.Session()
        dataset = None

        try:

            print(
                f"[{date}] Processing attempt "
                f"{attempt}/{MAX_RETRIES}"
            )

            # Open remote IMERG dataset.
            dataset = xr.open_dataset(
                opendap_url,
                engine="pydap",
                session=session
            )

            # Calculate rainfall for all 15 DS divisions.
            print(
                f"Processing rainfall for {formatted_date}..."
            )

            results = aggregate_ds_rainfall(
                dataset,
                date=formatted_date
            )

            # --------------------------------------------------
            # Validate Aggregated Results
            # --------------------------------------------------

            if len(results) != 15:
                raise ValueError(
                    f"Expected 15 DS divisions, got {len(results)}"
                )

            if results["ds_division"].nunique() != 15:
                raise ValueError(
                    "Duplicate or missing DS division records."
                )

            if results["date"].astype(str).ne(
                formatted_date
            ).any():
                raise ValueError(
                    "Output contains an incorrect date."
                )

            for column in [
                "area_weighted_mean_mm_day",
                "median_mm_day"
            ]:

                values = pd.to_numeric(
                    results[column],
                    errors="coerce"
                )

                if values.isna().any():
                    raise ValueError(
                        f"Missing values in {column}."
                    )

                if not np.isfinite(values).all():
                    raise ValueError(
                        f"Non-finite values in {column}."
                    )

            if (
                results["overlapping_pixel_count"] <= 0
            ).any():
                raise ValueError(
                    "Invalid overlapping pixel count."
                )

            # --------------------------------------------------
            # Save Daily CSV
            # --------------------------------------------------

            temporary_file = output_file.with_suffix(".tmp")

            results.to_csv(
                temporary_file,
                index=False
            )

            # Replace the final output only after saving succeeds.
            temporary_file.replace(output_file)

            # Verify the saved file.
            if not is_valid_output(date):
                raise ValueError(
                    "Saved CSV failed output validation."
                )

            # --------------------------------------------------
            # Update Manifest: SUCCESS
            # --------------------------------------------------

            update_manifest(
                date=date,
                status="SUCCESS",
                output_file=output_file,
                increment_attempt=False
            )

            return {
                "date": date,
                "status": "SUCCESS",
                "message": str(output_file)
            }

        except Exception as error:

            last_error = error

            print(
                f"[{date}] Attempt {attempt} failed: {error}"
            )

            if attempt < MAX_RETRIES:

                wait_time = 2 * attempt

                print(
                    f"[{date}] Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

        finally:

            if dataset is not None:
                dataset.close()

            session.close()

    # --------------------------------------------------
    # Record Final Failure
    # --------------------------------------------------

    update_manifest(
        date=date,
        status="FAILED",
        error_message=str(last_error),
        increment_attempt=False
    )

    return {
        "date": date,
        "status": "FAILED",
        "message": str(last_error)
    }


# --------------------------------------------------
# 5. Main Downloader
# --------------------------------------------------

def download_rainfall(
    start_date=START_DATE,
    end_date=END_DATE
):

    # --------------------------------------------------
    # Prepare Output Directory
    # --------------------------------------------------

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("=" * 65)
    print("BADULLA IMERG PRODUCTION DOWNLOADER")
    print("=" * 65)

    print(f"Period: {start_date} to {end_date}")
    print(f"Workers: {MAX_WORKERS}")

    # --------------------------------------------------
    # Initialize Manifest
    # --------------------------------------------------

    print("\nInitializing manifest...")

    manifest = initialize_manifest(
        start_date,
        end_date
    )

    print(
        f"Manifest records: {len(manifest)}"
    )

    # --------------------------------------------------
    # Authenticate with NASA Earthdata
    # --------------------------------------------------

    print("\nLogging in to NASA Earthdata...")

    earthaccess.login(
        strategy="interactive"
    )

    # --------------------------------------------------
    # Search for Daily IMERG Granules
    # --------------------------------------------------

    print("\nSearching for IMERG granules...")

    search_start = time.perf_counter()

    granules = earthaccess.search_data(
        short_name=COLLECTION,
        version=VERSION,
        temporal=(start_date, end_date),
        count=500
    )

    search_time = time.perf_counter() - search_start

    print(
        f"Granules found: {len(granules)}"
    )

    print(
        f"Search time: {search_time:.2f} seconds"
    )

    # --------------------------------------------------
    # Build Unique Date Lookup
    # --------------------------------------------------

    granule_by_date = {}

    for granule in granules:

        date, _ = extract_granule_info(granule)

        if date in granule_by_date:

            raise ValueError(
                f"Duplicate granule found for {date}"
            )

        granule_by_date[date] = granule

    # --------------------------------------------------
    # Validate Granule Date Coverage
    # --------------------------------------------------

    expected_dates = set(
        generate_expected_dates(
            start_date,
            end_date
        )
    )

    found_dates = set(granule_by_date)

    missing_dates = sorted(
        expected_dates - found_dates
    )

    unexpected_granule_dates = sorted(
        found_dates - expected_dates
    )

    if missing_dates or unexpected_granule_dates:

        raise RuntimeError(
            "IMERG granule date coverage mismatch.\n"
            f"Missing dates: {missing_dates}\n"
            f"Unexpected granule dates: {unexpected_granule_dates}"
        )

    # --------------------------------------------------
    # Identify Dates Requiring Processing
    # --------------------------------------------------

    pending_granules = []

    print("\nChecking existing daily outputs...")

    for date in sorted(granule_by_date):

        granule = granule_by_date[date]

        if is_valid_output(date):

            output_file = (
                OUTPUT_DIR
                / f"badulla_ds_rainfall_{date}.csv"
            )

            update_manifest(
                date=date,
                status="SUCCESS",
                output_file=output_file,
                increment_attempt=False
            )

            print(
                f"SKIPPED: {date} | Existing output is valid."
            )

        else:

            pending_granules.append(granule)

    print(
        f"\nDates requiring processing: "
        f"{len(pending_granules)}"
    )

    # --------------------------------------------------
    # Process Granules in Parallel
    # --------------------------------------------------

    start_time = time.perf_counter()

    results = []

    if pending_granules:

        with ThreadPoolExecutor(
            max_workers=MAX_WORKERS,
            thread_name_prefix="IMERG"
        ) as executor:

            futures = {
                executor.submit(
                    process_granule,
                    granule
                ): granule
                for granule in pending_granules
            }

            for future in as_completed(futures):

                try:

                    result = future.result()

                except Exception as error:

                    granule = futures[future]

                    date, _ = extract_granule_info(granule)

                    result = {
                        "date": date,
                        "status": "ERROR",
                        "message": str(error)
                    }

                    print(
                        f"ERROR: {date} | {error}"
                    )

                results.append(result)

                print(
                    f"{result['status']}: "
                    f"{result['date']} | "
                    f"{result['message']}"
                )

    elapsed_time = (
        time.perf_counter() - start_time
    )

    # --------------------------------------------------
    # Validate Manifest Coverage
    # --------------------------------------------------

    summary = validate_date_coverage(
        start_date,
        end_date
    )

    # --------------------------------------------------
    # Display Download Summary
    # --------------------------------------------------

    print("\n" + "=" * 65)
    print("DOWNLOAD SUMMARY")
    print("=" * 65)

    print(
        f"Expected dates: {summary['expected_count']}"
    )

    print(
        f"Recorded dates: {summary['recorded_count']}"
    )

    print(
        f"Successful dates: {summary['successful_count']}"
    )

    print(
        f"Failed dates: {summary['failed_count']}"
    )

    print(
        f"Pending dates: {summary['pending_count']}"
    )

    print(
        f"Processing dates: {summary['processing_count']}"
    )

    print(
        f"Missing dates: {summary['missing_dates']}"
    )

    print(
        "Other manifest dates (outside current period): "
        f"{summary['outside_period_dates']}"
    )

    print(
        f"Unexpected granule dates: {unexpected_granule_dates}"
    )

    print(
        f"\nProcessing time: {elapsed_time:.2f} seconds"
    )

    print("\nOutput directory:")
    print(OUTPUT_DIR)

    print("\nManifest file:")
    print(MANIFEST_FILE)

    print("=" * 65)

    return summary


# --------------------------------------------------
# 6. Run Script
# --------------------------------------------------

if __name__ == "__main__":

    download_rainfall()
