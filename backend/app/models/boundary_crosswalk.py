
from datetime import date, datetime

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class BoundaryCrosswalk(Base):
    __tablename__ = "boundary_crosswalks"

    __table_args__ = (
        UniqueConstraint(
            "source_system",
            "source_area_code",
            "effective_from",
            name="uq_boundary_source_effective_date",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    source_system: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    source_area_code: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    source_area_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    reporting_area_id: Mapped[int] = mapped_column(
        ForeignKey("reporting_areas.id"),
        nullable=False,
    )

    effective_from: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    effective_to: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


# Different datasets might use different geographical codes for the same reporting area. 
# This table maps external codes to our system's reporting areas.

# The effective dates help us handle historical boundary changes.