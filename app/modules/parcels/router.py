"""FastAPI routes for parcel management and public parcel status."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.dependencies import CurrentUser, DbSession, require_roles
from app.modules.parcels.schemas import (
    ParcelAssignCourier,
    ParcelCreate,
    ParcelFilterParams,
    ParcelResponse,
    ParcelStatusUpdate,
    ParcelUpdate,
    PublicParcelStatusResponse,
)
from app.modules.parcels.service import ParcelService
from app.shared.pagination import PaginatedResponse, PaginationParams
from app.shared.users.models import User, UserRole

router = APIRouter(prefix="/parcels", tags=["Parcels"])
public_router = APIRouter(prefix="/public/colis", tags=["Public"])


def get_parcel_service(db: DbSession) -> ParcelService:
    """Dependency provider for ParcelService."""
    return ParcelService(db)


ParcelServiceDep = Annotated[ParcelService, Depends(get_parcel_service)]


@public_router.get("/{parcel_id}/statut", response_model=PublicParcelStatusResponse)
def get_public_parcel_status(
    parcel_id: int,
    service: ParcelServiceDep,
) -> PublicParcelStatusResponse:
    """Publicly retrieve a parcel's status, last update time, and destination city."""
    return service.get_public_status(parcel_id)


@router.post("", response_model=ParcelResponse, status_code=status.HTTP_201_CREATED)
def create_parcel(
    payload: ParcelCreate,
    service: ParcelServiceDep,
    current_user: Annotated[
        User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.CLIENT_EXPEDITEUR))
    ],
) -> ParcelResponse:
    """Create a new parcel and record its initial status history entry."""
    return service.create_parcel(payload, current_user=current_user)


@router.get("", response_model=PaginatedResponse[ParcelResponse])
def list_parcels(
    service: ParcelServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    filters: Annotated[ParcelFilterParams, Depends()],
    current_user: CurrentUser,
) -> PaginatedResponse[ParcelResponse]:
    """List parcels with filtering, search, sorting, and pagination."""
    return service.list_parcels(
        pagination=pagination,
        filters=filters,
        current_user=current_user,
    )


@router.get("/{parcel_id}", response_model=ParcelResponse)
def get_parcel(
    parcel_id: int,
    service: ParcelServiceDep,
    current_user: CurrentUser,
) -> ParcelResponse:
    """Retrieve a parcel by ID."""
    return service.get_parcel(parcel_id, current_user=current_user)


@router.patch(
    "/{parcel_id}",
    response_model=ParcelResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def update_parcel(
    parcel_id: int,
    payload: ParcelUpdate,
    service: ParcelServiceDep,
) -> ParcelResponse:
    """Update parcel metadata (manager only)."""
    return service.update_parcel(parcel_id, payload)


@router.patch(
    "/{parcel_id}/assign",
    response_model=ParcelResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def assign_courier(
    parcel_id: int,
    payload: ParcelAssignCourier,
    service: ParcelServiceDep,
) -> ParcelResponse:
    """Assign a courier to a parcel (manager only)."""
    return service.assign_courier(parcel_id, payload)


@router.patch("/{parcel_id}/status", response_model=ParcelResponse)
def update_parcel_status(
    parcel_id: int,
    payload: ParcelStatusUpdate,
    service: ParcelServiceDep,
    current_user: Annotated[
        User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.LIVREUR))
    ],
) -> ParcelResponse:
    """Transition a parcel to the next allowed status."""
    return service.update_status(parcel_id, payload, current_user=current_user)


@router.delete(
    "/{parcel_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def delete_parcel(parcel_id: int, service: ParcelServiceDep) -> None:
    """Delete a parcel (manager only)."""
    service.delete_parcel(parcel_id)
