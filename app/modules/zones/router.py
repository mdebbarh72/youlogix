"""API router for zones."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import DbSession
from app.modules.zones.schemas import ZoneResponse, ZoneUpdate, ZoneCreate
from app.modules.zones.service import ZoneService
from app.shared.pagination import PaginatedResponse, PaginationParams

router = APIRouter(prefix="/zone", tags=['zones'])


def get_zone_service(db: DbSession) -> ZoneService:
    return ZoneService(db)

ZoneServiceDep = Annotated[ZoneService, Depends(get_zone_service)]


@router.post("", response_model = ZoneResponse, status_code=status.HTTP_201_CREATED)
def create_zone(payload: ZoneCreate, service: ZoneServiceDep) -> ZoneResponse:
    return service.create_zone(payload)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(zone_id: int, service = ZoneService) -> ZoneResponse:
    return service.get_zone(zone_id)



@router.get("", response_model=PaginatedResponse[ZoneResponse])
def list_zone(
    service: ZoneServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    search: str | None = Query(default = None, min_length = 1, max_length=100),
) -> PaginatedResponse[ZoneResponse]:
    return service.list_zones(pagination = pagination, search = search)



@router.patch("/{zone_id}", response_model= ZoneResponse)
def update_zone(zone_id: int, payload= ZoneUpdate, service = ZoneServiceDep) -> ZoneResponse:
    return service.update_zone(zone_id, payload)



@router.delete("/{zone_id}", status_code = status.HTTP_204_NO_CONTENT)
def delete_zone(zone_id: int, service = ZoneServiceDep) -> None:
    service.delete_zone(zone_id)