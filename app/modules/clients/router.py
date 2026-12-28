"""FastAPI routes for sender clients."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import DbSession, require_roles
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate
from app.modules.clients.service import ClientService
from app.modules.parcels.schemas import ParcelFilterParams, ParcelResponse
from app.modules.parcels.service import ParcelService
from app.shared.pagination import PaginatedResponse, PaginationParams
from app.shared.users.models import User, UserRole

router = APIRouter(prefix="/clients", tags=["Clients"])


def get_client_service(db: DbSession) -> ClientService:
    """Dependency provider for ClientService."""
    return ClientService(db)


ClientServiceDep = Annotated[ClientService, Depends(get_client_service)]


@router.post(
    "",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def create_client(payload: ClientCreate, service: ClientServiceDep) -> ClientResponse:
    """Create a new sender client (manager only)."""
    return service.create_client(payload)


@router.get(
    "",
    response_model=PaginatedResponse[ClientResponse],
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def list_clients(
    service: ClientServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> PaginatedResponse[ClientResponse]:
    """List sender clients with pagination, sorting, and optional search (manager only)."""
    return service.list_clients(pagination=pagination, search=search)


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(
    client_id: int,
    service: ClientServiceDep,
    current_user: Annotated[
        User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.CLIENT_EXPEDITEUR))
    ],
) -> ClientResponse:
    """Retrieve a sender client by ID."""
    return service.get_client(client_id, current_user=current_user)


@router.get("/{client_id}/parcels", response_model=PaginatedResponse[ParcelResponse])
def list_client_parcels(
    client_id: int,
    service: ClientServiceDep,
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends()],
    current_user: Annotated[
        User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.CLIENT_EXPEDITEUR))
    ],
) -> PaginatedResponse[ParcelResponse]:
    """List parcels belonging to a specific sender client."""
    service.get_client(client_id, current_user=current_user)
    return ParcelService(db).list_parcels(
        pagination=pagination,
        filters=ParcelFilterParams(client_id=client_id),
        current_user=current_user,
    )


@router.patch("/{client_id}", response_model=ClientResponse)
def update_client(
    client_id: int,
    payload: ClientUpdate,
    service: ClientServiceDep,
    current_user: Annotated[
        User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.CLIENT_EXPEDITEUR))
    ],
) -> ClientResponse:
    """Update a sender client."""
    return service.update_client(client_id, payload, current_user=current_user)


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def delete_client(client_id: int, service: ClientServiceDep) -> None:
    """Delete a sender client (manager only)."""
    service.delete_client(client_id)
