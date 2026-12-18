"""Pydantic schemas for sender clients."""

from pydantic import Field

from app.modules.users.schemas import (
    EmailStrType,
    UserBase,
    UserCreateBase,
    UserResponseBase,
    UserUpdateBase,
)


class ClientBase(UserBase):
    """Shared client fields."""

    email: EmailStrType
    address: str = Field(min_length=1, max_length=255)


class ClientCreate(ClientBase, UserCreateBase):
    """Schema for creating a sender client."""


class ClientUpdate(UserUpdateBase):
    """Schema for updating a sender client."""

    email: EmailStrType | None = None
    address: str | None = Field(default=None, min_length=1, max_length=255)


class ClientResponse(ClientBase, UserResponseBase):
    """Schema for sender client responses."""
