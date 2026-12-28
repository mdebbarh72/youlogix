"""Business logic for sender clients."""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.core.logger import get_logger
from app.modules.clients.mapper import (
    to_client_list_response,
    to_client_model,
    to_client_response,
)
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate
from app.shared.pagination import PaginatedResponse, PaginationParams
from app.shared.users.models import User, UserRole

logger = get_logger(__name__)


class ClientService:
    """Service layer for sender client operations."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ClientRepository(db)

    @staticmethod
    def _ensure_client_access(client_id: int, current_user: User | None) -> None:
        if (
            current_user is not None
            and current_user.role == UserRole.CLIENT_EXPEDITEUR
            and current_user.id != client_id
        ):
            raise ForbiddenError("You can only access your own client profile.")

    def create_client(self, data: ClientCreate) -> ClientResponse:
        """Create a new sender client if email is unique."""
        if self.repo.get_by_email(data.email):
            raise ConflictError(f"User with email '{data.email}' already exists.")

        client = self.repo.create(to_client_model(data))
        self.db.commit()
        logger.info("client_created client_id=%s email=%s", client.id, client.email)
        return to_client_response(client)

    def get_client(
        self,
        client_id: int,
        current_user: User | None = None,
    ) -> ClientResponse:
        """Retrieve a client by ID (enforcing ownership for CLIENT_EXPEDITEUR)."""
        self._ensure_client_access(client_id, current_user)
        client = self.repo.get_by_id(client_id)
        if not client:
            raise NotFoundError(f"Client {client_id} not found.")
        return to_client_response(client)

    def list_clients(
        self,
        pagination: PaginationParams,
        search: str | None = None,
    ) -> PaginatedResponse[ClientResponse]:
        """List clients with pagination, sorting, and optional search."""
        clients, total = self.repo.list_paginated(pagination=pagination, search=search)
        return to_client_list_response(
            clients=clients,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
        )

    def update_client(
        self,
        client_id: int,
        data: ClientUpdate,
        current_user: User | None = None,
    ) -> ClientResponse:
        """Update an existing client (enforcing ownership for CLIENT_EXPEDITEUR)."""
        self._ensure_client_access(client_id, current_user)
        client = self.repo.get_by_id(client_id)
        if not client:
            raise NotFoundError(f"Client {client_id} not found.")

        updates = data.model_dump(exclude_unset=True)
        new_email = updates.get("email")
        if new_email and new_email != client.email and self.repo.get_by_email(new_email):
            raise ConflictError(f"User with email '{new_email}' already exists.")

        updated = self.repo.update(client, **updates)
        self.db.commit()
        logger.info("client_updated client_id=%s", client_id)
        return to_client_response(updated)

    def delete_client(self, client_id: int) -> None:
        """Delete a client if they have no associated parcels."""
        client = self.repo.get_by_id(client_id)
        if not client:
            raise NotFoundError(f"Client {client_id} not found.")
        if client.client_parcels:
            raise ConflictError(
                f"Cannot delete client {client_id} because they have associated parcels."
            )

        self.repo.delete(client)
        self.db.commit()
        logger.info("client_deleted client_id=%s", client_id)
