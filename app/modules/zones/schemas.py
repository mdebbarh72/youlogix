"""Pydantic schemas for delivery zones."""

from pydantic import BaseModel, ConfigDict, Field


class ZoneBase(BaseModel):
    """Shared zone fields."""

    name: str = Field(min_length=1, max_length=100)
    zip_code: str = Field(min_length=1, max_length=20)


class ZoneCreate(ZoneBase):
    """Schema for creating a delivery zone."""


class ZoneUpdate(BaseModel):
    """Schema for updating a delivery zone."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    zip_code: str | None = Field(default=None, min_length=1, max_length=20)


class ZoneResponse(ZoneBase):
    """Schema for delivery zone responses."""

    model_config = ConfigDict(from_attributes=True)

    id: int
