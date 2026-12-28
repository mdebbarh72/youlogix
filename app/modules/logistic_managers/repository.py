"""SQLAlchemy repository for logistic managers (backed by User with role GESTIONNAIRE)."""

from collections.abc import Sequence
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.shared.pagination import PaginationParams, paginate_query
from app.shared.users.models import User, UserRole


class LogisticManagerRepository:
    """Data access layer for logistic manager User entities."""

    ALLOWED_SORT_FIELDS = {"id", "last_name", "first_name", "email", "created_at"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, manager: User) -> User:
        """Persist a new logistic manager (used by seed script)."""
        self.db.add(manager)
        self.db.flush()
        self.db.refresh(manager)
        return manager

    def get_by_id(self, manager_id: int) -> User | None:
        """Retrieve a logistic manager by ID."""
        stmt = select(User).where(
            User.id == manager_id,
            User.role == UserRole.GESTIONNAIRE,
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
        """List logistic managers with optional search, sorting, and pagination."""
        stmt = select(User).where(User.role == UserRole.GESTIONNAIRE)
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
            model=User,
            stmt=stmt,
            pagination=pagination,
            allowed_sort_fields=self.ALLOWED_SORT_FIELDS,
        )

    def update(self, manager: User, **fields: Any) -> User:
        """Update fields on an existing logistic manager."""
        for key, value in fields.items():
            setattr(manager, key, value)
        self.db.flush()
        self.db.refresh(manager)
        return manager
