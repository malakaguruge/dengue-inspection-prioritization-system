
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class DataQualityRecord(Base):
    __tablename__ = "data_quality_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    reporting_area_id: Mapped[int | None] = mapped_column(
        ForeignKey("reporting_areas.id"),
        nullable=True,
        index=True,
    )

    data_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    issue_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    source_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="open",
        nullable=False,
    )

#This table records problems found in imported dengue and rainfall data.