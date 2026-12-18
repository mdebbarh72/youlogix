from typing import Annotated

from fastapi import APIRouter, Query, Depends, status

from app.core.dependencies import DbSession
from app.modules.users.schemas import (
    LogisticManagerCreate,
    LogisticManagerUpdate,
    LogisticManagerResponse
)

from app.modules.users.service import LogisticManagerService
from app.shared.pagination import PaginatedResponse, PaginationParams

router = APIRouter(prefix = "/logistic-managers", tags=["Logistic Managers"])

def get_logistic_manager_service(db: DbSession) -> LogisticManagerService:
    return LogisticManagerService(db)

LogisticManagerServiceDep = Annotated[
    LogisticManagerService, Depends(get_logistic_manager_service)
]

@router.get("", response_model = PaginatedResponse[LogisticManagerResponse])
def list_managers(
    service : LogisticManagerServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    search: str | None = Query(default = None, min_length = 1, max_length = 100)
) -> PaginatedResponse[LogisticManagerResponse]:
    return service.list_managers(pagination=pagination, search = search)

@router.get("/{manager_id}", response_model = LogisticManagerResponse)
def get_manager(manager_id: int, service : LogisticManagerServiceDep) -> LogisticManagerResponse:
    return service.get_manager(manager_id)

@router.patch("/manager_id", response_model = LogisticManagerResponse)
def update_manager(
    manager_id: int,
    payload: LogisticManagerUpdate,
    service: LogisticManagerServiceDep
) -> LogisticManagerResponse:
    return service.update_manager(manager_id, payload)

@router.delete('/{manager_id}', status_code = status.HTTP_204_NO_CONTENT)
def delete_manager(manager_id:int , service: LogisticManagerService) -> LogisticManagerResponse:
    return service.delete_manager(manager_id)

