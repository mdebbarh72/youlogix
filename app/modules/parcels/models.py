"""SQLAlchemy models for parcels."""

from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.clients.models import Client
    from app.modules.couriers.models import Courier
    from app.modules.recipients.models import Recipient
    from app.modules.tracking.models import StatusHistory
    from app.modules.zones.models import Zone


class Status(StrEnum):
    """Parcel delivery lifecycle statuses."""

    created = "created"
    collected = "collected"
    in_stock = "in_stock"
    in_transit = "in_transit"
    delivered = "delivered"


class Parcel(Base):
    """Parcel shipment entity."""

    __tablename__ = "parcels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    weight: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[Status] = mapped_column(
        Enum(Status, name="status"),
        default=Status.created,
        nullable=False,
    )
    city: Mapped[str] = mapped_column(String(100), nullable=False)

    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)
    recipient_id: Mapped[int] = mapped_column(ForeignKey("recipients.id"), nullable=False)
    courier_id: Mapped[int | None] = mapped_column(ForeignKey("couriers.id"), nullable=True)
    zone_id: Mapped[int] = mapped_column(ForeignKey("zones.id"), nullable=False)

    client: Mapped["Client"] = relationship(back_populates="parcels")
    recipient: Mapped["Recipient"] = relationship(back_populates="parcels")
    courier: Mapped["Courier | None"] = relationship(back_populates="parcels")
    zone: Mapped["Zone"] = relationship(back_populates="parcels")
    status_history: Mapped[list["StatusHistory"]] = relationship(
        back_populates="parcel",
        cascade="all, delete-orphan",
    )
