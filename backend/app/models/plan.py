#shared table 

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Plan(Base):
    __tablename__ = "plans"

    __table_args__ = (
        CheckConstraint(
            "total_available_hours >= 0",
            name="ck_plans_available_hours_nonnegative",
        ),
        CheckConstraint(
            "status IN ('draft', 'pending', 'approved', 'revised')",
            name="ck_plans_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    week_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="draft",
    )

    total_available_hours: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=0,
    )

    created_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )

    approved_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
    )

    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    override_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    created_by = relationship(
        "User",
        foreign_keys=[created_by_user_id],
    )

    approved_by = relationship(
        "User",
        foreign_keys=[approved_by_user_id],
    )

#The plans table stores an inspection plan for a particular week. 
# It also records who created and approved the plan.