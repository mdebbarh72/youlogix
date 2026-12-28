"""Shared SQLAlchemy User model and role/vehicle enums."""

from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.parcels.models import Parcel
    from app.modules.zones.models import Zone


class UserRole(StrEnum):
    """Supported application user roles."""

    GESTIONNAIRE = "GESTIONNAIRE"
    LIVREUR = "LIVREUR"
    CLIENT_EXPEDITEUR = "CLIENT_EXPEDITEUR"


class VehicleType(StrEnum):
    """Supported courier vehicle types."""

    car = "car"
    bike = "bike"
    bycicle = "bycicle"
    truck = "truck"


class User(Base):
    """Unified user entity for managers, couriers, and sender clients."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="userrole"),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(30), nullable=False)

    # Role-specific profile attributes
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    vehicle: Mapped[VehicleType | None] = mapped_column(
        Enum(VehicleType, name="vehicletype"),
        nullable=True,
    )
    zone_id: Mapped[int | None] = mapped_column(
        ForeignKey("zones.id"),
        nullable=True,
    )

    zone: Mapped["Zone | None"] = relationship(back_populates="couriers")
    client_parcels: Mapped[list["Parcel"]] = relationship(
        foreign_keys="Parcel.client_id",
        back_populates="client",
    )
    courier_parcels: Mapped[list["Parcel"]] = relationship(
        foreign_keys="Parcel.courier_id",
        back_populates="courier",
    )
