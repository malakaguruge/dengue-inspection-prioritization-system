import secrets

from sqlalchemy import func,select

from app.db.session import SessionLocal

from datetime import date, timedelta

from app.models import DengueObservation

import random
from datetime import date, timedelta

from sqlalchemy import select
from app.models import RainfallObservation
from app.models import (
    User,
    ReportingArea,
    DengueObservation,
    RainfallObservation,
)
from app.core.security import hash_password

from app.models import PHITeam

from decimal import Decimal

from app.models import OperationalInput, ReportingArea, PHITeam


SAMPLE_USERS = [
    {
        "name": "System Administrator",
        "email": "admin@dips.test",
        "role": "admin",
    },
    {
        "name": "Area Supervisor",
        "email": "supervisor@dips.test",
        "role": "supervisor",
    },
    {
        "name": "PHI Officer",
        "email": "phi@dips.test",
        "role": "phi",
    },
    {
        "name": "Read-only Observer",
        "email": "observer@dips.test",
        "role": "observer",
    },
]


SAMPLE_AREAS = [
    {"code": "CO", "name": "Colombo", "area_type": "district"},
    {"code": "GAM", "name": "Gampaha", "area_type": "district"},
    {"code": "KAL", "name": "Kalutara", "area_type": "district"},
    {"code": "KAN", "name": "Kandy", "area_type": "district"},
    {"code": "GAL", "name": "Galle", "area_type": "district"},
    {"code": "MAT", "name": "Matara", "area_type": "district"},
    {"code": "KUR", "name": "Kurunegala", "area_type": "district"},
]


def seed_users(db):
    print("\nSeeding development users...\n")

    for user_data in SAMPLE_USERS:
        existing_user = db.scalar(
            select(User).where(
                User.email == user_data["email"]
            )
        )

        if existing_user:
            print(f"Skipped existing user: {user_data['email']}")
            continue

        temporary_password = secrets.token_urlsafe(16)

        new_user = User(
            name=user_data["name"],
            email=user_data["email"],
            password_hash=hash_password(temporary_password),
            role=user_data["role"],
            is_active=True,
        )

        db.add(new_user)

        print(f"Created user: {user_data['email']}")
        print(f"Role: {user_data['role']}")
        print(f"Temporary password: {temporary_password}")
        print("-" * 45)

    db.commit()
    print("\nUser seeding completed!")


def seed_reporting_areas(db):
    print("\nSeeding reporting areas...\n")

    for area_data in SAMPLE_AREAS:
        existing_area = db.scalar(
            select(ReportingArea).where(
                ReportingArea.code == area_data["code"]
            )
        )

        if existing_area:
            print(f"Skipped existing area: {area_data['name']}")
            continue

        new_area = ReportingArea(
            code=area_data["code"],
            name=area_data["name"],
            area_type=area_data["area_type"],
            parent_area_id=None,
            is_active=True,
        )

        db.add(new_area)

        print(f"Created area: {area_data['name']}")

    db.commit()
    print("\nReporting-area seeding completed!")


# Synthetic weekly dengue cases for development and testing.
# Values are illustrative, NOT real dengue statistics.

def seed_dengue_observations(db):
    print("\nSeeding weekly dengue observations...\n")

    areas = db.scalars(
        select(ReportingArea).order_by(ReportingArea.id)
    ).all()

    # Starting case counts for each district.
    base_cases = {
        "CO": 120,
        "GAM": 90,
        "KAL": 65,
        "KAN": 45,
        "GAL": 55,
        "MAT": 40,
        "KUR": 35,
    }

    # Use a fixed historical window for reproducible test data.
    first_week = date(2026, 1, 5)

    for area in areas:
        initial_cases = base_cases.get(area.code, 30)

        for week_number in range(26):
            period_start = first_week + timedelta(
                weeks=week_number
            )

            period_end = period_start + timedelta(days=6)

            # Create a deterministic synthetic variation.
            case_count = max(
                0,
                initial_cases
                + ((week_number * 7 + area.id * 3) % 31)
                - 15,
            )

            existing = db.scalar(
                select(DengueObservation).where(
                    DengueObservation.reporting_area_id == area.id,
                    DengueObservation.period_start == period_start,
                    DengueObservation.period_type == "weekly",
                )
            )

            if existing:
                continue

            observation = DengueObservation(
                reporting_area_id=area.id,
                period_start=period_start,
                period_end=period_end,
                period_type="weekly",
                case_count=case_count,
                source_name="Synthetic Development Dataset",
                source_date=period_end,
            )

            db.add(observation)

    db.commit()

    total = db.scalar(
        select(DengueObservation).count()
    ) if False else db.query(DengueObservation).count()

    print(f"Dengue observation seeding completed: {total} records")

def seed_rainfall_observations(db):
    areas = db.scalars(
        select(ReportingArea).order_by(ReportingArea.id)
    ).all()

    if not areas:
        print("No reporting areas found. Seed areas first.")
        return

    start_date = date(2026, 1, 5)
    total_days = 26 * 7

    random.seed(42)

    inserted_count = 0

    for area in areas:
        for day_number in range(total_days):
            observation_date = start_date + timedelta(days=day_number)

            existing_record = db.scalar(
                select(RainfallObservation).where(
                    RainfallObservation.reporting_area_id == area.id,
                    RainfallObservation.observation_date == observation_date,
                )
            )

            if existing_record:
                continue

            # Generate reproducible synthetic daily rainfall.
            # Some days have no rain; other days have varying rainfall.
            if random.random() < 0.35:
                rainfall = 0.00
            else:
                rainfall = round(random.uniform(1.0, 45.0), 2)

            rainfall_record = RainfallObservation(
                reporting_area_id=area.id,
                observation_date=observation_date,
                rainfall_mm=rainfall,
                source_name="Synthetic Development Dataset",
                source_date=observation_date,
            )

            db.add(rainfall_record)
            inserted_count += 1

    db.commit()

    total_records = db.scalar(
        select(func.count()).select_from(RainfallObservation)
    )

    print(f"Rainfall observations inserted: {inserted_count}")
    print(f"Total rainfall observations: {total_records}")

def seed_phi_teams(db):
    teams = [
        "Colombo PHI Team 01",
        "Gampaha PHI Team 01",
        "Kandy PHI Team 01",
        "Galle PHI Team 01",
    ]

    inserted_count = 0

    for team_name in teams:
        existing_team = db.scalar(
            select(PHITeam).where(
                PHITeam.team_name == team_name
            )
        )

        if existing_team:
            continue

        team = PHITeam(
            team_name=team_name,
            is_active=True,
        )

        db.add(team)
        inserted_count += 1

    db.commit()

    print(f"PHI teams inserted: {inserted_count}")
#For now, team_lead_user_id is left as None. 
# This avoids assigning a team to a user who may not actually be its leader. 


def seed_operational_inputs(db):
    week_start = date(2026, 6, 29)

    # Illustrative development values, not real operational data.
    sample_inputs = {
        "CO": {"hours": 80, "backlog": 35, "duration": 45, "coverage": 80},
        "GAM": {"hours": 70, "backlog": 28, "duration": 40, "coverage": 75},
        "KAL": {"hours": 60, "backlog": 22, "duration": 45, "coverage": 75},
        "KAN": {"hours": 65, "backlog": 18, "duration": 40, "coverage": 70},
        "GAL": {"hours": 55, "backlog": 20, "duration": 45, "coverage": 75},
        "MAT": {"hours": 50, "backlog": 15, "duration": 40, "coverage": 70},
        "KUR": {"hours": 55, "backlog": 17, "duration": 45, "coverage": 70},
    }

    # Find existing PHI teams.
    teams = db.scalars(select(PHITeam)).all()

    team_by_name = {
        team.team_name: team.id
        for team in teams
    }

    # Connect teams to matching districts where possible.
    team_mapping = {
        "CO": "Colombo PHI Team 01",
        "GAM": "Gampaha PHI Team 01",
        "KAN": "Kandy PHI Team 01",
        "GAL": "Galle PHI Team 01",
    }

    areas = db.scalars(
        select(ReportingArea).order_by(ReportingArea.id)
    ).all()

    inserted_count = 0

    for area in areas:
        values = sample_inputs.get(area.code)

        if values is None:
            continue

        # Avoid duplicate records for the same area and week.
        existing_input = db.scalar(
            select(OperationalInput).where(
                OperationalInput.reporting_area_id == area.id,
                OperationalInput.week_start == week_start,
            )
        )

        if existing_input:
            continue

        team_name = team_mapping.get(area.code)
        team_id = team_by_name.get(team_name) if team_name else None

        operational_input = OperationalInput(
            reporting_area_id=area.id,
            phi_team_id=team_id,
            week_start=week_start,
            available_team_hours=Decimal(str(values["hours"])),
            backlog_count=values["backlog"],
            average_visit_duration_minutes=Decimal(
                str(values["duration"])
            ),
            coverage_target=Decimal(str(values["coverage"])),
            is_simulated=True,
            source_name="Synthetic Development Dataset",
        )

        db.add(operational_input)
        inserted_count += 1

    db.commit()

    print(f"Operational inputs inserted: {inserted_count}")


def seed_database():
    db = SessionLocal()

    try:
        seed_users(db)
        seed_reporting_areas(db)
        seed_dengue_observations(db)
        seed_rainfall_observations(db)
        seed_phi_teams(db)
        seed_operational_inputs(db)
        print("\nAll seed operations completed successfully!")

    except Exception:
        db.rollback()
        print("\nSeeding failed. Database changes rolled back.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
