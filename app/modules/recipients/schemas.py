"""Pydantic schemas for parcel recipients."""

from pydantic import Field

from app.modules.users.schemas import (
    EmailStrType,
    UserBase,
    UserCreateBase,
    UserResponseBase,
    UserUpdateBase,
)


class RecipientBase(UserBase):
    """Shared recipient fields."""

    email: EmailStrType
    address: str = Field(min_length=1, max_length=255)


class RecipientCreate(RecipientBase, UserCreateBase):
    """Schema for creating a recipient."""


class RecipientUpdate(UserUpdateBase):
    """Schema for updating a recipient."""

    email: EmailStrType | None = None
    address: str | None = Field(default=None, min_length=1, max_length=255)


class RecipientResponse(RecipientBase, UserResponseBase):
    """Schema for recipient responses."""
