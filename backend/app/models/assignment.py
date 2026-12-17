
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Assignment(Base):
    __tablename__ = "assignments"

    __table_args__ = (
        CheckConstraint(
            "allocated_hours >= 0",
            name="ck_assignments_allocated_hours_nonnegative",
        ),
        CheckConstraint(
            "planned_visits >= 0",
            name="ck_assignments_planned_visits_nonnegative",
        ),
        CheckConstraint(
            "completed_visits >= 0 "
            "AND completed_visits <= planned_visits",
            name="ck_assignments_completed_visits_valid",
        ),
        CheckConstraint(
            "status IN ('planned', 'in_progress', 'completed', 'unable')",
            name="ck_assignments_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    plan_id: Mapped[int] = mapped_column(
        ForeignKey("plans.id"),
        nullable=False,
    )

    reporting_area_id: Mapped[int] = mapped_column(
        ForeignKey("reporting_areas.id"),
        nullable=False,
    )

    phi_team_id: Mapped[int] = mapped_column(
        ForeignKey("phi_teams.id"),
        nullable=False,
    )

    assigned_to_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
    )

    allocated_hours: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        nullable=False,
    )

    planned_visits: Mapped[int] = mapped_column(
        nullable=False,
        default=0,
    )

    completed_visits: Mapped[int] = mapped_column(
        nullable=False,
        default=0,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="planned",
    )

    is_locked: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
    )

    unable_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    plan = relationship("Plan")
    reporting_area = relationship("ReportingArea")
    phi_team = relationship("PHITeam")
    assigned_to = relationship("User")

#The assignments table connects an inspection plan with its reporting area and assigned PHI team. 
# It also tracks the progress of inspection work.