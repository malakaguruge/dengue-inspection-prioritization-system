from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class PHITeam(Base):
    __tablename__ = "phi_teams"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    team_name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    team_lead_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    team_lead = relationship("User")

    # team_name stores the PHI team's name.
    # team_lead_user_id connects the team to a user who leads it.
    # is_active indicates whether the team is currently active.
    # created_at records when the team was created.