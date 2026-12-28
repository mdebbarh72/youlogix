"""FastAPI routes for logistic managers (read & profile update only)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import DbSession, require_roles
from app.modules.logistic_managers.schemas import (
    LogisticManagerResponse,
    LogisticManagerUpdate,
)
from app.modules.logistic_managers.service import LogisticManagerService
from app.shared.pagination import PaginatedResponse, PaginationParams
from app.shared.users.models import UserRole

router = APIRouter(
    prefix="/logistic-managers",
    tags=["Logistic Managers"],
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)


def get_logistic_manager_service(db: DbSession) -> LogisticManagerService:
    """Dependency provider for LogisticManagerService."""
    return LogisticManagerService(db)


LogisticManagerServiceDep = Annotated[
    LogisticManagerService, Depends(get_logistic_manager_service)
]


@router.get("", response_model=PaginatedResponse[LogisticManagerResponse])
def list_managers(
    service: LogisticManagerServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> PaginatedResponse[LogisticManagerResponse]:
    """List logistic managers."""
    return service.list_managers(pagination=pagination, search=search)


@router.get("/{manager_id}", response_model=LogisticManagerResponse)
def get_manager(manager_id: int, service: LogisticManagerServiceDep) -> LogisticManagerResponse:
    """Retrieve a logistic manager by ID."""
    return service.get_manager(manager_id)


@router.patch("/{manager_id}", response_model=LogisticManagerResponse)
def update_manager(
    manager_id: int,
    payload: LogisticManagerUpdate,
    service: LogisticManagerServiceDep,
) -> LogisticManagerResponse:
    """Update a logistic manager's profile."""
    return service.update_manager(manager_id, payload)
