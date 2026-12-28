"""FastAPI routes for delivery couriers."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.dependencies import DbSession, require_roles
from app.modules.couriers.schemas import (
    CourierCreate,
    CourierFilterParams,
    CourierResponse,
    CourierUpdate,
)
from app.modules.couriers.service import CourierService
from app.modules.parcels.schemas import ParcelFilterParams, ParcelResponse
from app.modules.parcels.service import ParcelService
from app.shared.pagination import PaginatedResponse, PaginationParams
from app.shared.users.models import User, UserRole

router = APIRouter(prefix="/couriers", tags=["Couriers"])


def get_courier_service(db: DbSession) -> CourierService:
    """Dependency provider for CourierService."""
    return CourierService(db)


CourierServiceDep = Annotated[CourierService, Depends(get_courier_service)]


@router.post(
    "",
    response_model=CourierResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def create_courier(payload: CourierCreate, service: CourierServiceDep) -> CourierResponse:
    """Create a new delivery courier (manager only)."""
    return service.create_courier(payload)


@router.get(
    "",
    response_model=PaginatedResponse[CourierResponse],
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def list_couriers(
    service: CourierServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    filters: Annotated[CourierFilterParams, Depends()],
) -> PaginatedResponse[CourierResponse]:
    """List couriers with optional filtering, sorting, and pagination (manager only)."""
    return service.list_couriers(pagination=pagination, filters=filters)


@router.get("/{courier_id}", response_model=CourierResponse)
def get_courier(
    courier_id: int,
    service: CourierServiceDep,
    current_user: Annotated[
        User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.LIVREUR))
    ],
) -> CourierResponse:
    """Retrieve a courier by ID."""
    return service.get_courier(courier_id, current_user=current_user)


@router.get("/{courier_id}/parcels", response_model=PaginatedResponse[ParcelResponse])
def list_courier_parcels(
    courier_id: int,
    service: CourierServiceDep,
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends()],
    current_user: Annotated[
        User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.LIVREUR))
    ],
) -> PaginatedResponse[ParcelResponse]:
    """List parcels assigned to a specific courier."""
    service.get_courier(courier_id, current_user=current_user)
    return ParcelService(db).list_parcels(
        pagination=pagination,
        filters=ParcelFilterParams(courier_id=courier_id),
        current_user=current_user,
    )


@router.patch(
    "/{courier_id}",
    response_model=CourierResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def update_courier(
    courier_id: int,
    payload: CourierUpdate,
    service: CourierServiceDep,
) -> CourierResponse:
    """Update a courier's details or assigned zone (manager only)."""
    return service.update_courier(courier_id, payload)


@router.delete(
    "/{courier_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def delete_courier(courier_id: int, service: CourierServiceDep) -> None:
    """Delete a courier (manager only)."""
    service.delete_courier(courier_id)
