"""Explicit mapping functions between User (courier) ORM models and Pydantic schemas."""

from collections.abc import Sequence

from app.modules.couriers.schemas import CourierCreate, CourierResponse
from app.shared.pagination import PaginatedResponse
from app.shared.security import hash_password
from app.shared.users.models import User, UserRole


def to_courier_response(courier: User) -> CourierResponse:
    """Map a User (LIVREUR) ORM model to a CourierResponse schema."""
    return CourierResponse(
        id=courier.id,
        email=courier.email,
        role=courier.role,
        is_active=courier.is_active,
        created_at=courier.created_at,
        last_name=courier.last_name,
        first_name=courier.first_name,
        phone=courier.phone,
        vehicle=courier.vehicle,
        zone_id=courier.zone_id,
    )


def to_courier_list_response(
    couriers: Sequence[User],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[CourierResponse]:
    """Map a sequence of courier User models to a paginated response."""
    return PaginatedResponse.create(
        items=[to_courier_response(courier) for courier in couriers],
        total=total,
        page=page,
        page_size=page_size,
    )


def to_courier_model(data: CourierCreate) -> User:
    """Map a CourierCreate schema to a User ORM model with LIVREUR role."""
    return User(
        last_name=data.last_name,
        first_name=data.first_name,
        phone=data.phone,
        email=data.email,
        vehicle=data.vehicle,
        zone_id=data.zone_id,
        password=hash_password(data.password),
        role=UserRole.LIVREUR,
        is_active=True,
    )
