"""Explicit mapping functions between Client ORM models and Pydantic schemas."""

from collections.abc import Sequence

from app.modules.clients.models import Client
from app.modules.clients.schemas import ClientCreate, ClientResponse
from app.shared.pagination import PaginatedResponse


def to_client_response(client: Client) -> ClientResponse:
    """Map a Client ORM model to a ClientResponse schema."""
    return ClientResponse(
        id=client.id,
        user_type=client.user_type,
        last_name=client.last_name,
        first_name=client.first_name,
        phone=client.phone,
        email=client.email,
        address=client.address,
    )


def to_client_list_response(
    clients: Sequence[Client],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[ClientResponse]:
    """Map a sequence of Client models to a paginated response."""
    return PaginatedResponse.create(
        items=[to_client_response(client) for client in clients],
        total=total,
        page=page,
        page_size=page_size,
    )


def to_client_model(data: ClientCreate, password_hash: str) -> Client:
    """Map a ClientCreate schema to a Client ORM model."""
    return Client(
        last_name=data.last_name,
        first_name=data.first_name,
        phone=data.phone,
        email=data.email,
        address=data.address,
        password=password_hash,
    )
