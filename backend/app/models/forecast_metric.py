from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ForecastMetric(Base):
    __tablename__ = "forecast_metrics"

    __table_args__ = (
        CheckConstraint(
            "evaluation_end >= evaluation_start",
            name="ck_forecast_metrics_evaluation_dates",
        ),
        CheckConstraint(
            "forecast_horizon_days > 0",
            name="ck_forecast_metrics_horizon_positive",
        ),
        CheckConstraint(
            "mae >= 0",
            name="ck_forecast_metrics_mae_nonnegative",
        ),
        CheckConstraint(
            "interval_coverage >= 0 AND interval_coverage <= 1",
            name="ck_forecast_metrics_coverage_range",
        ),
        CheckConstraint(
            "interval_width >= 0",
            name="ck_forecast_metrics_width_nonnegative",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    model_version: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    evaluation_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    evaluation_end: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    forecast_horizon_days: Mapped[int] = mapped_column(
        Numeric(10, 0),
        nullable=False,
    )

    baseline_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    mae: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        nullable=False,
    )

    interval_coverage: Mapped[Decimal] = mapped_column(
        Numeric(6, 4),
        nullable=False,
    )

    interval_width: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        nullable=False,
    )

    evaluated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
