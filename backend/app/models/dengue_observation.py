
from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class DengueObservation(Base):
    __tablename__ = "dengue_observations"

    __table_args__ = (
        CheckConstraint(
            "case_count >= 0",
            name="check_dengue_case_count_nonnegative",
        ),
        CheckConstraint(
            "period_type IN ('weekly', 'monthly')",
            name="check_dengue_period_type",
        ),
        CheckConstraint(
            "period_end >= period_start",
            name="check_dengue_period_dates",
        ),
        UniqueConstraint(
            "reporting_area_id",
            "period_start",
            "period_type",
            name="uq_dengue_area_period",
        ),
    ) #The unique constraint prevents duplicate observations for the same area, 
        #period start and period type

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    reporting_area_id: Mapped[int] = mapped_column(
        ForeignKey("reporting_areas.id"),
        nullable=False,
        index=True,
    )

    period_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    period_end: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    period_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="weekly",
    )

    case_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    source_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    source_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    imported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

