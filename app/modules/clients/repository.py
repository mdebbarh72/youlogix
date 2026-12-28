"""SQLAlchemy repository for sender clients (backed by User with role CLIENT_EXPEDITEUR)."""

from collections.abc import Sequence
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.shared.pagination import PaginationParams, paginate_query
from app.shared.users.models import User, UserRole


class ClientRepository:
    """Data access layer for sender client User entities."""

    ALLOWED_SORT_FIELDS = {"id", "last_name", "first_name", "email", "created_at"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, client: User) -> User:
        """Persist a new client User entity in the current transaction."""
        self.db.add(client)
        self.db.flush()
        self.db.refresh(client)
        return client

    def get_by_id(self, client_id: int) -> User | None:
        """Retrieve a sender client by primary key."""
        stmt = select(User).where(
            User.id == client_id,
            User.role == UserRole.CLIENT_EXPEDITEUR,
        )
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> User | None:
        """Retrieve any user by email address (emails are globally unique)."""
        stmt = select(User).where(User.email == email)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        pagination: PaginationParams,
        search: str | None = None,
    ) -> tuple[Sequence[User], int]:
        """List sender clients with optional search, sorting, and pagination."""
        stmt = select(User).where(User.role == UserRole.CLIENT_EXPEDITEUR)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    User.first_name.ilike(pattern),
                    User.last_name.ilike(pattern),
                    User.email.ilike(pattern),
                )
            )
        return paginate_query(
            db=self.db,
            stmt=stmt,
            model=User,
            pagination=pagination,
            allowed_sort_fields=self.ALLOWED_SORT_FIELDS,
        )

    def update(self, client: User, **fields: Any) -> User:
        """Apply field updates to an existing client User entity."""
        for key, value in fields.items():
            setattr(client, key, value)
        self.db.flush()
        self.db.refresh(client)
        return client

    def delete(self, client: User) -> None:
        """Delete a client User entity from the database."""
        self.db.delete(client)
        self.db.flush()
