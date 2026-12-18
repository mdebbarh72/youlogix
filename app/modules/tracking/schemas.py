"""Pydantic schemas for parcel status history tracking."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.modules.parcels.models import Status


class StatusHistoryBase(BaseModel):
    """Shared status history fields."""

    parcel_id: int = Field(gt=0)
    old_status: Status
    new_status: Status


class StatusHistoryCreate(StatusHistoryBase):
    """Schema for recording a parcel status transition."""


class StatusHistoryResponse(StatusHistoryBase):
    """Schema for status history responses."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
