
import calendar
import earthaccess

# Authenticate with NASA Earthdata
auth = earthaccess.login(strategy="interactive")

START_YEAR = 1998
END_YEAR = 2025

print("\nIMERG Annual Granule Completeness Check")
print("=" * 65)

for year in range(START_YEAR, END_YEAR + 1):

    # Our provisional study period ends on 30 September 2025
    start_date = f"{year}-01-01"
    end_date = f"{year}-09-30" if year == 2025 else f"{year}-12-31"

    granules = earthaccess.search_data(
        short_name="GPM_3IMERGDF",
        version="07",
        temporal=(start_date, end_date),
        count=400
    )

    expected_days = (
        273 if year == 2025
        else 366 if calendar.isleap(year)
        else 365
    )

    available_days = len(granules)
    missing_count = expected_days - available_days

    status = "COMPLETE" if missing_count == 0 else "CHECK REQUIRED"

    print(
        f"{year}: "
        f"{available_days}/{expected_days} granules | "
        f"Missing: {missing_count} | {status}"
    )

print("\nAnnual completeness check completed.")
