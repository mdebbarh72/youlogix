"""SQLAlchemy repository for delivery couriers (backed by User with role LIVREUR)."""

from collections.abc import Sequence
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.couriers.schemas import CourierFilterParams
from app.shared.pagination import PaginationParams, paginate_query
from app.shared.users.models import User, UserRole


class CourierRepository:
    """Data access layer for courier User entities."""

    ALLOWED_SORT_FIELDS = {"id", "last_name", "first_name", "vehicle", "zone_id", "created_at"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, courier: User) -> User:
        """Persist a new courier User entity in the current transaction."""
        self.db.add(courier)
        self.db.flush()
        self.db.refresh(courier)
        return courier

    def get_by_id(self, courier_id: int) -> User | None:
        """Retrieve a courier by primary key."""
        stmt = select(User).where(
            User.id == courier_id,
            User.role == UserRole.LIVREUR,
        )
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> User | None:
        """Retrieve any user by email address (emails are globally unique)."""
        stmt = select(User).where(User.email == email)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        pagination: PaginationParams,
        filters: CourierFilterParams | None = None,
    ) -> tuple[Sequence[User], int]:
        """List couriers with optional filtering, sorting, and pagination."""
        stmt = select(User).where(User.role == UserRole.LIVREUR)
        if filters:
            if filters.zone_id is not None:
                stmt = stmt.where(User.zone_id == filters.zone_id)
            if filters.vehicle is not None:
                stmt = stmt.where(User.vehicle == filters.vehicle)
        return paginate_query(
            db=self.db,
            stmt=stmt,
            model=User,
            pagination=pagination,
            allowed_sort_fields=self.ALLOWED_SORT_FIELDS,
        )

    def update(self, courier: User, **fields: Any) -> User:
        """Apply field updates to an existing courier User entity."""
        for key, value in fields.items():
            setattr(courier, key, value)
        self.db.flush()
        self.db.refresh(courier)
        return courier

    def delete(self, courier: User) -> None:
        """Delete a courier User entity from the database."""
        self.db.delete(courier)
        self.db.flush()
