"""SQLAlchemy models for tracking."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.parcels.models import Status

if TYPE_CHECKING:
    from app.modules.parcels.models import Parcel


class StatusHistory(Base):
    """Historical record of parcel status transitions."""

    __tablename__ = "status_histories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    old_status: Mapped[Status] = mapped_column(
        Enum(Status, name="status"),
        nullable=False,
    )
    new_status: Mapped[Status] = mapped_column(
        Enum(Status, name="status"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    parcel_id: Mapped[int] = mapped_column(
        ForeignKey("parcels.id", ondelete="CASCADE"),
        nullable=False,
    )

    parcel: Mapped["Parcel"] = relationship(back_populates="status_history")
