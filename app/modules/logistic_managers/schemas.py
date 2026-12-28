"""Pydantic schemas for logistic managers."""

from app.shared.users.schemas import (
    EmailStrType,
    UserResponseBase,
    UserUpdateBase,
)


class LogisticManagerUpdate(UserUpdateBase):
    """Schema for updating a logistic manager profile."""

    email: EmailStrType | None = None


class LogisticManagerResponse(UserResponseBase):
    """Schema for logistic manager responses."""
