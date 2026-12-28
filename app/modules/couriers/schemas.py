"""Pydantic schemas for delivery couriers."""

from pydantic import BaseModel, Field

from app.shared.users.models import VehicleType
from app.shared.users.schemas import (
    EmailStrType,
    UserBase,
    UserCreateBase,
    UserResponseBase,
    UserUpdateBase,
)


class CourierBase(UserBase):
    """Shared courier fields."""

    vehicle: VehicleType
    zone_id: int = Field(gt=0)


class CourierCreate(CourierBase, UserCreateBase):
    """Schema for creating a courier."""


class CourierUpdate(UserUpdateBase):
    """Schema for updating a courier."""

    email: EmailStrType | None = None
    vehicle: VehicleType | None = None
    zone_id: int | None = Field(default=None, gt=0)


class CourierFilterParams(BaseModel):
    """Filter criteria for listing couriers."""

    zone_id: int | None = Field(default=None, gt=0)
    vehicle: VehicleType | None = None


class CourierResponse(CourierBase, UserResponseBase):
    """Schema for courier responses."""
