
from data_pipeline.rainfall.manifest_manager import (
    initialize_manifest,
    update_manifest,
    validate_date_coverage,
    MANIFEST_FILE
)


# --------------------------------------------------
# 1. Test Configuration
# --------------------------------------------------

START_DATE = "2025-01-01"
END_DATE = "2025-01-07"


# --------------------------------------------------
# 2. Initialize Manifest
# --------------------------------------------------

print("=" * 60)
print("IMERG MANIFEST TEST")
print("=" * 60)

print("\nInitializing manifest...")

manifest = initialize_manifest(
    START_DATE,
    END_DATE
)

print("\nINITIALIZED MANIFEST")
print(manifest.to_string(index=False))


# --------------------------------------------------
# 3. Simulate Successful Processing
# --------------------------------------------------

print("\nSimulating successful processing...")

update_manifest(
    date="20250101",
    status="SUCCESS",
    output_file="test_output_20250101.csv"
)


# --------------------------------------------------
# 4. Simulate Failed Processing
# --------------------------------------------------

print("Simulating failed processing...")

update_manifest(
    date="20250102",
    status="FAILED",
    error_message="Simulated test failure"
)


# --------------------------------------------------
# 5. Validate Date Coverage
# --------------------------------------------------

print("\nValidating date coverage...")

summary = validate_date_coverage(
    START_DATE,
    END_DATE
)

print("\nDATE COVERAGE SUMMARY")

for key, value in summary.items():

    print(f"{key}: {value}")


# --------------------------------------------------
# 6. Test Assertions
# --------------------------------------------------

assert summary["expected_count"] == 7
assert summary["recorded_count"] == 7
assert summary["successful_count"] == 1
assert summary["failed_count"] == 1
assert summary["pending_count"] == 5

assert len(summary["missing_dates"]) == 0
assert len(summary["unexpected_dates"]) == 0

print("\nManifest file:")
print(MANIFEST_FILE)

print("\n" + "=" * 60)
print("MANIFEST TEST PASSED")
print("=" * 60)
