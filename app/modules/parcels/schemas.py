"""Pydantic schemas for parcels."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.modules.parcels.models import Status


class ParcelBase(BaseModel):
    """Shared parcel fields."""

    description: str = Field(min_length=1, max_length=255)
    weight: float = Field(gt=0, description="Parcel weight in kilograms")
    city: str = Field(min_length=1, max_length=100)
    client_id: int = Field(gt=0)
    recipient_id: int = Field(gt=0)
    zone_id: int = Field(gt=0)


class ParcelCreate(ParcelBase):
    """Schema for creating a parcel."""

    courier_id: int | None = Field(default=None, gt=0)


class ParcelUpdate(BaseModel):
    """Schema for updating parcel details."""

    description: str | None = Field(default=None, min_length=1, max_length=255)
    weight: float | None = Field(default=None, gt=0)
    city: str | None = Field(default=None, min_length=1, max_length=100)
    client_id: int | None = Field(default=None, gt=0)
    recipient_id: int | None = Field(default=None, gt=0)
    zone_id: int | None = Field(default=None, gt=0)


class ParcelAssignCourier(BaseModel):
    """Schema for assigning a courier to a parcel."""

    courier_id: int = Field(gt=0)


class ParcelStatusUpdate(BaseModel):
    """Schema for updating a parcel's delivery status."""

    status: Status


class ParcelFilterParams(BaseModel):
    """Filter and search criteria for listing parcels."""

    status: Status | None = None
    zone_id: int | None = Field(default=None, gt=0)
    city: str | None = Field(default=None, min_length=1, max_length=100)
    client_id: int | None = Field(default=None, gt=0)
    recipient_id: int | None = Field(default=None, gt=0)
    courier_id: int | None = Field(default=None, gt=0)
    search: str | None = Field(default=None, min_length=1, max_length=100)


class ParcelResponse(ParcelBase):
    """Schema for parcel responses."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    status: Status
    courier_id: int | None = None


class PublicParcelStatusResponse(BaseModel):
    """Public non-sensitive parcel status response."""

    status: Status
    last_updated: datetime | None = None
    city: str
