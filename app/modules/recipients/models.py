"""SQLAlchemy models for recipients."""

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.modules.users.models import User

if TYPE_CHECKING:
    from app.modules.parcels.models import Parcel


class Recipient(User):
    """Parcel recipient user."""

    __tablename__ = "recipients"

    id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)

    parcels: Mapped[list["Parcel"]] = relationship(back_populates="recipient")

    __mapper_args__ = {
        "polymorphic_identity": "recipient",
    }
