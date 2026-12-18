"""Explicit mapping functions between Courier ORM models and Pydantic schemas."""

from collections.abc import Sequence

from app.modules.couriers.models import Courier
from app.modules.couriers.schemas import CourierCreate, CourierResponse
from app.shared.pagination import PaginatedResponse


def to_courier_response(courier: Courier) -> CourierResponse:
    """Map a Courier ORM model to a CourierResponse schema."""
    return CourierResponse(
        id=courier.id,
        user_type=courier.user_type,
        last_name=courier.last_name,
        first_name=courier.first_name,
        phone=courier.phone,
        vehicle=courier.vehicle,
        zone_id=courier.zone_id,
    )


def to_courier_list_response(
    couriers: Sequence[Courier],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[CourierResponse]:
    """Map a sequence of Courier models to a paginated response."""
    return PaginatedResponse.create(
        items=[to_courier_response(courier) for courier in couriers],
        total=total,
        page=page,
        page_size=page_size,
    )


def to_courier_model(data: CourierCreate, password_hash: str) -> Courier:
    """Map a CourierCreate schema to a Courier ORM model."""
    return Courier(
        last_name=data.last_name,
        first_name=data.first_name,
        phone=data.phone,
        vehicle=data.vehicle,
        zone_id=data.zone_id,
        password=password_hash,
    )
