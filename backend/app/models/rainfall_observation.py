
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class RainfallObservation(Base):
    __tablename__ = "rainfall_observations"

    __table_args__ = (
        CheckConstraint(
            "rainfall_mm >= 0",
            name="check_rainfall_nonnegative",
        ),
        UniqueConstraint(
            "reporting_area_id",
            "observation_date",
            name="uq_rainfall_area_date",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    reporting_area_id: Mapped[int] = mapped_column(
        ForeignKey("reporting_areas.id"),
        nullable=False,
        index=True,
    )

    observation_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    rainfall_mm: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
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
