
from pathlib import Path
from datetime import datetime, timedelta
from threading import RLock

import pandas as pd


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MANIFEST_DIR = (
    PROJECT_ROOT
    / "data"
    / "metadata"
    / "rainfall"
)

MANIFEST_FILE = MANIFEST_DIR / "imerg_download_manifest.csv"

MANIFEST_COLUMNS = [
    "date",
    "status",
    "attempt_count",
    "processed_at",
    "output_file",
    "error_message"
]

TEXT_COLUMNS = [
    "date",
    "status",
    "processed_at",
    "output_file",
    "error_message"
]

# Prevent concurrent threads from modifying the manifest together.
_MANIFEST_LOCK = RLock()


# --------------------------------------------------
# 2. Generate Expected Daily Dates
# --------------------------------------------------

def generate_expected_dates(start_date, end_date):

    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    if end < start:
        raise ValueError(
            "End date cannot be earlier than start date."
        )

    dates = []
    current_date = start

    while current_date <= end:
        dates.append(current_date.strftime("%Y%m%d"))
        current_date += timedelta(days=1)

    return dates


# --------------------------------------------------
# 3. Create or Load Manifest
# --------------------------------------------------

def load_manifest():

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)

    if MANIFEST_FILE.exists():

        manifest = pd.read_csv(
            MANIFEST_FILE,
            dtype={
                column: "string"
                for column in TEXT_COLUMNS
            }
        )

        for column in MANIFEST_COLUMNS:
            if column not in manifest.columns:
                manifest[column] = pd.NA

        manifest = manifest[MANIFEST_COLUMNS]

    else:

        manifest = pd.DataFrame({
            column: pd.Series(dtype="string")
            for column in TEXT_COLUMNS
        })

        manifest["attempt_count"] = pd.Series(dtype="int64")
        manifest = manifest[MANIFEST_COLUMNS]

    for column in TEXT_COLUMNS:
        manifest[column] = manifest[column].astype("string")

    manifest["attempt_count"] = pd.to_numeric(
        manifest["attempt_count"],
        errors="coerce"
    ).fillna(0).astype("int64")

    return manifest


# --------------------------------------------------
# 4. Save Manifest
# --------------------------------------------------

def save_manifest(manifest):

    with _MANIFEST_LOCK:

        MANIFEST_DIR.mkdir(parents=True, exist_ok=True)

        manifest = manifest[MANIFEST_COLUMNS].copy()

        temporary_file = MANIFEST_FILE.with_suffix(".tmp")

        manifest.to_csv(
            temporary_file,
            index=False
        )

        temporary_file.replace(MANIFEST_FILE)


# --------------------------------------------------
# 5. Initialize Manifest
# --------------------------------------------------

def initialize_manifest(start_date, end_date):

    with _MANIFEST_LOCK:

        manifest = load_manifest()

        expected_dates = generate_expected_dates(
            start_date,
            end_date
        )

        existing_dates = set(
            manifest["date"].dropna().tolist()
        )

        new_records = []

        for date in expected_dates:

            if date not in existing_dates:

                new_records.append({
                    "date": date,
                    "status": "PENDING",
                    "attempt_count": 0,
                    "processed_at": pd.NA,
                    "output_file": pd.NA,
                    "error_message": pd.NA
                })

        if new_records:

            new_df = pd.DataFrame(new_records)

            for column in TEXT_COLUMNS:
                new_df[column] = new_df[column].astype("string")

            manifest = pd.concat(
                [manifest, new_df],
                ignore_index=True
            )

        manifest = manifest.drop_duplicates(
            subset=["date"],
            keep="last"
        )

        manifest = manifest.sort_values(
            "date"
        ).reset_index(drop=True)

        save_manifest(manifest)

        return manifest


# --------------------------------------------------
# 6. Update One Date's Status
# --------------------------------------------------

def update_manifest(
    date,
    status,
    output_file=None,
    error_message=None,
    increment_attempt=True
):

    with _MANIFEST_LOCK:

        manifest = load_manifest()

        matching_rows = manifest.index[
            manifest["date"] == str(date)
        ]

        if len(matching_rows) == 0:
            raise ValueError(
                f"Date {date} is not initialized in the manifest."
            )

        index = matching_rows[0]

        if increment_attempt:
            manifest.at[index, "attempt_count"] = (
                int(manifest.at[index, "attempt_count"]) + 1
            )

        manifest.at[index, "status"] = str(status)

        if status == "SUCCESS":

            manifest.at[index, "processed_at"] = (
                datetime.now().isoformat(timespec="seconds")
            )

        else:

            manifest.at[index, "processed_at"] = pd.NA

        manifest.at[index, "output_file"] = (
            str(output_file)
            if output_file is not None
            else pd.NA
        )

        manifest.at[index, "error_message"] = (
            str(error_message)
            if error_message is not None
            else pd.NA
        )

        save_manifest(manifest)


# --------------------------------------------------
# 7. Validate Date Coverage
# --------------------------------------------------

def validate_date_coverage(start_date, end_date):

    manifest = load_manifest()

    expected_dates = set(
        generate_expected_dates(start_date, end_date)
    )

    recorded_dates = set(
        manifest["date"].dropna().tolist()
    )

    missing_dates = sorted(
        expected_dates - recorded_dates
    )

    # These dates belong to other processing periods.
    # They are not errors in a cumulative manifest.
    outside_period_dates = sorted(
        recorded_dates - expected_dates
    )

    relevant = manifest[
        manifest["date"].isin(expected_dates)
    ]

    successful_count = int(
        (relevant["status"] == "SUCCESS").sum()
    )

    failed_count = int(
        (relevant["status"] == "FAILED").sum()
    )

    pending_count = int(
        (relevant["status"] == "PENDING").sum()
    )

    processing_count = int(
        (relevant["status"] == "PROCESSING").sum()
    )

    return {
        "expected_count": len(expected_dates),
        "recorded_count": len(
            expected_dates.intersection(recorded_dates)
        ),
        "successful_count": successful_count,
        "failed_count": failed_count,
        "pending_count": pending_count,
        "processing_count": processing_count,
        "missing_dates": missing_dates,
        "outside_period_dates": outside_period_dates
    }
