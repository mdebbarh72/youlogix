"""SQLAlchemy repository for sender clients."""

from collections.abc import Sequence
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.clients.models import Client
from app.shared.pagination import PaginationParams, paginate_query


class ClientRepository:
    """Data access layer for Client entities."""

    ALLOWED_SORT_FIELDS = {"id", "last_name", "first_name", "email"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, client: Client) -> Client:
        """Persist a new Client entity in the current transaction."""
        self.db.add(client)
        self.db.flush()
        self.db.refresh(client)
        return client

    def get_by_id(self, client_id: int) -> Client | None:
        """Retrieve a Client by primary key."""
        stmt = select(Client).where(Client.id == client_id)
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> Client | None:
        """Retrieve a Client by email address."""
        stmt = select(Client).where(Client.email == email)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        pagination: PaginationParams,
        search: str | None = None,
    ) -> tuple[Sequence[Client], int]:
        """List clients with optional search, sorting, and pagination."""
        stmt = select(Client)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Client.first_name.ilike(pattern),
                    Client.last_name.ilike(pattern),
                    Client.email.ilike(pattern),
                )
            )
        return paginate_query(
            db=self.db,
            stmt=stmt,
            model=Client,
            pagination=pagination,
            allowed_sort_fields=self.ALLOWED_SORT_FIELDS,
        )

    def update(self, client: Client, **fields: Any) -> Client:
        """Apply field updates to an existing Client entity."""
        for key, value in fields.items():
            setattr(client, key, value)
        self.db.flush()
        self.db.refresh(client)
        return client

    def delete(self, client: Client) -> None:
        """Delete a Client entity from the database."""
        self.db.delete(client)
        self.db.flush()
