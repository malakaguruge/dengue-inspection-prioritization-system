
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Forecast(Base):
    __tablename__ = "forecasts"

    __table_args__ = (
        CheckConstraint(
            "low_value >= 0 AND central_value >= 0 AND high_value >= 0",
            name="check_forecast_values_nonnegative",
        ),
        CheckConstraint(
            "low_value <= central_value AND central_value <= high_value",
            name="check_forecast_value_order",
        ),
        CheckConstraint(
            "horizon_days > 0",
            name="check_forecast_horizon_positive",
        ),
        UniqueConstraint(
            "reporting_area_id",
            "forecast_date",
            "horizon_days",
            "model_version",
            name="uq_forecast_area_date_horizon_model",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    reporting_area_id: Mapped[int] = mapped_column(
        ForeignKey("reporting_areas.id"),
        nullable=False,
        index=True,
    )

    forecast_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    target_period_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    target_period_end: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    horizon_days: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    low_value: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    central_value: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    high_value: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    model_version: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    data_freshness: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    workload_input_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

#This allows us to support a 30-day forecast horizon if the team confirms it.

#The proposal's primary forecast remains next week's reported dengue cases. 
# A 30-day horizon is an additional configurable possibility, not a replacement.