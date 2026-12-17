from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class OperationalInput(Base):
    __tablename__ = "operational_inputs"

    __table_args__ = (
        CheckConstraint(
            "available_team_hours >= 0",
            name="ck_operational_inputs_available_hours_nonnegative",
        ),
        CheckConstraint(
            "backlog_count >= 0",
            name="ck_operational_inputs_backlog_nonnegative",
        ),
        CheckConstraint(
            "average_visit_duration_minutes > 0",
            name="ck_operational_inputs_visit_duration_positive",
        ),
        CheckConstraint(
            "coverage_target >= 0 AND coverage_target <= 100",
            name="ck_operational_inputs_coverage_target_range",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    reporting_area_id: Mapped[int] = mapped_column(
        ForeignKey("reporting_areas.id"),
        nullable=False,
    )

    phi_team_id: Mapped[int | None] = mapped_column(
        ForeignKey("phi_teams.id"),
        nullable=True,
    )

    week_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    available_team_hours: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        nullable=False,
    )

    backlog_count: Mapped[int] = mapped_column(
        nullable=False,
        default=0,
    )

    average_visit_duration_minutes: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        nullable=False,
    )

    coverage_target: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
    )

    is_simulated: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    source_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    reporting_area = relationship("ReportingArea")
    phi_team = relationship("PHITeam")

    #This model stores the operational information used 
    # when calculating inspection workload and allocating teams.