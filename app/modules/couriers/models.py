"""SQLAlchemy models for couriers."""

from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.modules.users.models import User

if TYPE_CHECKING:
    from app.modules.parcels.models import Parcel
    from app.modules.zones.models import Zone


class VehicleType(StrEnum):
    """Supported courier vehicle types."""

    car = "car"
    bike = "bike"
    bycicle = "bycicle"
    truck = "truck"


class Courier(User):
    """Delivery courier user."""

    __tablename__ = "couriers"

    id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    vehicle: Mapped[VehicleType] = mapped_column(
        Enum(VehicleType, name="vehicletype"),
        nullable=False,
    )
    zone_id: Mapped[int] = mapped_column(
        ForeignKey("zones.id"),
        nullable=False,
    )

    zone: Mapped["Zone"] = relationship(back_populates="couriers")
    parcels: Mapped[list["Parcel"]] = relationship(back_populates="courier")

    __mapper_args__ = {
        "polymorphic_identity": "courier",
    }
