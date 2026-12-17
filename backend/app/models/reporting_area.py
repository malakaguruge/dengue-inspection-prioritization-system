
import code
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ReportingArea(Base):
    __tablename__ = "reporting_areas"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    area_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    parent_area_id: Mapped[int | None] = mapped_column(
        ForeignKey("reporting_areas.id"),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    parent_area: Mapped["ReportingArea | None"] = relationship(
        "ReportingArea",
        remote_side="ReportingArea.id",
        back_populates="child_areas",
    )

    child_areas: Mapped[list["ReportingArea"]] = relationship(
        "ReportingArea",
        back_populates="parent_area",
    )


#It stores geographical reporting areas.

#For example:
#id	code	name	area_type
#1	BAD	    Badulla	district
#2	KAN	    Kandy	district

#The parent_area_id allows hierarchical geographical structures if required later.