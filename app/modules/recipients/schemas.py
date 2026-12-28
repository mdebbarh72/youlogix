"""Pydantic schemas for parcel recipients."""

from pydantic import ConfigDict, Field

from app.shared.users.schemas import EmailStrType, UserBase, UserUpdateBase


class RecipientBase(UserBase):
    """Shared recipient fields."""

    email: EmailStrType
    address: str = Field(min_length=1, max_length=255)


class RecipientCreate(RecipientBase):
    """Schema for creating a recipient."""


class RecipientUpdate(UserUpdateBase):
    """Schema for updating a recipient."""

    email: EmailStrType | None = None
    address: str | None = Field(default=None, min_length=1, max_length=255)


class RecipientResponse(RecipientBase):
    """Schema for recipient responses."""

    model_config = ConfigDict(from_attributes=True)

    id: int
