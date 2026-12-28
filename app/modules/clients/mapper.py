"""Explicit mapping functions between User (client) ORM models and Pydantic schemas."""

from collections.abc import Sequence

from app.modules.clients.schemas import ClientCreate, ClientResponse
from app.shared.pagination import PaginatedResponse
from app.shared.security import hash_password
from app.shared.users.models import User, UserRole


def to_client_response(client: User) -> ClientResponse:
    """Map a User (CLIENT_EXPEDITEUR) ORM model to a ClientResponse schema."""
    return ClientResponse(
        id=client.id,
        email=client.email,
        role=client.role,
        is_active=client.is_active,
        created_at=client.created_at,
        last_name=client.last_name,
        first_name=client.first_name,
        phone=client.phone,
        address=client.address or "",
    )


def to_client_list_response(
    clients: Sequence[User],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[ClientResponse]:
    """Map a sequence of client User models to a paginated response."""
    return PaginatedResponse.create(
        items=[to_client_response(client) for client in clients],
        total=total,
        page=page,
        page_size=page_size,
    )


def to_client_model(data: ClientCreate) -> User:
    """Map a ClientCreate schema to a User ORM model with CLIENT_EXPEDITEUR role."""
    return User(
        last_name=data.last_name,
        first_name=data.first_name,
        phone=data.phone,
        email=data.email,
        address=data.address,
        password=hash_password(data.password),
        role=UserRole.CLIENT_EXPEDITEUR,
        is_active=True,
    )
