"""FastAPI routes for parcel recipients."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import DbSession, require_roles
from app.modules.parcels.schemas import ParcelFilterParams, ParcelResponse
from app.modules.parcels.service import ParcelService
from app.modules.recipients.schemas import (
    RecipientCreate,
    RecipientResponse,
    RecipientUpdate,
)
from app.modules.recipients.service import RecipientService
from app.shared.pagination import PaginatedResponse, PaginationParams
from app.shared.users.models import User, UserRole

router = APIRouter(prefix="/recipients", tags=["Recipients"])


def get_recipient_service(db: DbSession) -> RecipientService:
    """Dependency provider for RecipientService."""
    return RecipientService(db)


RecipientServiceDep = Annotated[RecipientService, Depends(get_recipient_service)]


@router.post(
    "",
    response_model=RecipientResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.CLIENT_EXPEDITEUR))],
)
def create_recipient(
    payload: RecipientCreate,
    service: RecipientServiceDep,
) -> RecipientResponse:
    """Create a new recipient."""
    return service.create_recipient(payload)


@router.get(
    "",
    response_model=PaginatedResponse[RecipientResponse],
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.CLIENT_EXPEDITEUR))],
)
def list_recipients(
    service: RecipientServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> PaginatedResponse[RecipientResponse]:
    """List recipients with pagination, sorting, and optional search."""
    return service.list_recipients(pagination=pagination, search=search)


@router.get(
    "/{recipient_id}",
    response_model=RecipientResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.CLIENT_EXPEDITEUR))],
)
def get_recipient(recipient_id: int, service: RecipientServiceDep) -> RecipientResponse:
    """Retrieve a recipient by ID."""
    return service.get_recipient(recipient_id)


@router.get("/{recipient_id}/parcels", response_model=PaginatedResponse[ParcelResponse])
def list_recipient_parcels(
    recipient_id: int,
    service: RecipientServiceDep,
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends()],
    current_user: Annotated[User, Depends(require_roles(UserRole.GESTIONNAIRE))],
) -> PaginatedResponse[ParcelResponse]:
    """List parcels addressed to a specific recipient (manager only)."""
    service.get_recipient(recipient_id)
    return ParcelService(db).list_parcels(
        pagination=pagination,
        filters=ParcelFilterParams(recipient_id=recipient_id),
        current_user=current_user,
    )


@router.patch(
    "/{recipient_id}",
    response_model=RecipientResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def update_recipient(
    recipient_id: int,
    payload: RecipientUpdate,
    service: RecipientServiceDep,
) -> RecipientResponse:
    """Update a recipient (manager only)."""
    return service.update_recipient(recipient_id, payload)


@router.delete(
    "/{recipient_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def delete_recipient(recipient_id: int, service: RecipientServiceDep) -> None:
    """Delete a recipient (manager only)."""
    service.delete_recipient(recipient_id)
