"""Pydantic schemas for base users and logistic managers."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

EmailStrType = Annotated[
    str,
    Field(
        max_length=255,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
        description="Valid email address",
    ),
]


class UserBase(BaseModel):
    """Shared user identity fields."""

    last_name: str = Field(min_length=1, max_length=100)
    first_name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=4, max_length=30)


class UserCreateBase(UserBase):
    """Shared fields required when creating a user."""

    password: str = Field(min_length=6, max_length=255)


class UserUpdateBase(BaseModel):
    """Shared optional fields when updating a user."""

    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, min_length=4, max_length=30)


class UserResponseBase(UserBase):
    """Shared user output fields."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_type: str


class LogisticManagerCreate(UserCreateBase):
    """Schema for creating a logistic manager."""

    email: EmailStrType


class LogisticManagerUpdate(UserUpdateBase):
    """Schema for updating a logistic manager."""

    email: EmailStrType | None = None


class LogisticManagerResponse(UserResponseBase):
    """Schema for logistic manager responses."""

    email: str
