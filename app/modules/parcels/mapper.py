"""Explicit mapping functions between Parcel ORM models and Pydantic schemas."""

from collections.abc import Sequence

from app.modules.parcels.models import Parcel, Status
from app.modules.parcels.schemas import ParcelCreate, ParcelResponse
from app.shared.pagination import PaginatedResponse


def to_parcel_response(parcel: Parcel) -> ParcelResponse:
    """Map a Parcel ORM model to a ParcelResponse schema."""
    return ParcelResponse(
        id=parcel.id,
        description=parcel.description,
        weight=parcel.weight,
        status=parcel.status,
        city=parcel.city,
        client_id=parcel.client_id,
        recipient_id=parcel.recipient_id,
        courier_id=parcel.courier_id,
        zone_id=parcel.zone_id,
    )


def to_parcel_list_response(
    parcels: Sequence[Parcel],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[ParcelResponse]:
    """Map a sequence of Parcel models to a paginated response."""
    return PaginatedResponse.create(
        items=[to_parcel_response(parcel) for parcel in parcels],
        total=total,
        page=page,
        page_size=page_size,
    )


def to_parcel_model(data: ParcelCreate) -> Parcel:
    """Map a ParcelCreate schema to a Parcel ORM model."""
    return Parcel(
        description=data.description,
        weight=data.weight,
        status=Status.created,
        city=data.city,
        client_id=data.client_id,
        recipient_id=data.recipient_id,
        courier_id=data.courier_id,
        zone_id=data.zone_id,
    )
