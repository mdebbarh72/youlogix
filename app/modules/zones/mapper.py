"""Explicit mapping functions between Zone ORM models and Pydantic schemas."""

from collections.abc import Sequence

from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneResponse
from app.shared.pagination import PaginatedResponse


def to_zone_response(zone: Zone) -> ZoneResponse:
    """Map a Zone ORM model to a ZoneResponse schema."""
    return ZoneResponse(
        id=zone.id,
        name=zone.name,
        zip_code=zone.zip_code,
    )


def to_zone_list_response(
    zones: Sequence[Zone],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[ZoneResponse]:
    """Map a sequence of Zone models to a paginated response."""
    return PaginatedResponse.create(
        items=[to_zone_response(zone) for zone in zones],
        total=total,
        page=page,
        page_size=page_size,
    )


def to_zone_model(data: ZoneCreate) -> Zone:
    """Map a ZoneCreate schema to a Zone ORM model."""
    return Zone(
        name=data.name,
        zip_code=data.zip_code,
    )
