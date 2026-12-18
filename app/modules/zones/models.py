"""SQLAlchemy models for zones."""

from typing import TYPE_CHECKING

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.couriers.models import Courier
    from app.modules.parcels.models import Parcel


class Zone(Base):
    """Delivery zone entity."""

    __tablename__ = "zones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    zip_code: Mapped[str] = mapped_column(String(20), nullable=False)

    couriers: Mapped[list["Courier"]] = relationship(back_populates="zone")
    parcels: Mapped[list["Parcel"]] = relationship(back_populates="zone")
