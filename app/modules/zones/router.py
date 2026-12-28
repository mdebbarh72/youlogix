"""API router for zones."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import DbSession, get_current_user, require_roles
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate
from app.modules.zones.service import ZoneService
from app.shared.pagination import PaginatedResponse, PaginationParams
from app.shared.users.models import UserRole

router = APIRouter(prefix="/zone", tags=["zones"])


def get_zone_service(db: DbSession) -> ZoneService:
    """Dependency provider for ZoneService."""
    return ZoneService(db)


ZoneServiceDep = Annotated[ZoneService, Depends(get_zone_service)]


@router.post(
    "",
    response_model=ZoneResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def create_zone(payload: ZoneCreate, service: ZoneServiceDep) -> ZoneResponse:
    """Create a new delivery zone (manager only)."""
    return service.create_zone(payload)


@router.get(
    "/{zone_id}",
    response_model=ZoneResponse,
    dependencies=[Depends(get_current_user)],
)
def get_zone(zone_id: int, service: ZoneServiceDep) -> ZoneResponse:
    """Retrieve a delivery zone by ID."""
    return service.get_zone(zone_id)


@router.get(
    "",
    response_model=PaginatedResponse[ZoneResponse],
    dependencies=[Depends(get_current_user)],
)
def list_zone(
    service: ZoneServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> PaginatedResponse[ZoneResponse]:
    """List delivery zones."""
    return service.list_zones(pagination=pagination, search=search)


@router.patch(
    "/{zone_id}",
    response_model=ZoneResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def update_zone(zone_id: int, payload: ZoneUpdate, service: ZoneServiceDep) -> ZoneResponse:
    """Update a delivery zone (manager only)."""
    return service.update_zone(zone_id, payload)


@router.delete(
    "/{zone_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def delete_zone(zone_id: int, service: ZoneServiceDep) -> None:
    """Delete a delivery zone (manager only)."""
    service.delete_zone(zone_id)
