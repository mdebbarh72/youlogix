"""SQLAlchemy repository for delivery couriers."""

from collections.abc import Sequence
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.couriers.models import Courier
from app.modules.couriers.schemas import CourierFilterParams
from app.shared.pagination import PaginationParams, paginate_query


class CourierRepository:
    """Data access layer for Courier entities."""

    ALLOWED_SORT_FIELDS = {"id", "last_name", "first_name", "vehicle", "zone_id"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, courier: Courier) -> Courier:
        """Persist a new Courier entity in the current transaction."""
        self.db.add(courier)
        self.db.flush()
        self.db.refresh(courier)
        return courier

    def get_by_id(self, courier_id: int) -> Courier | None:
        """Retrieve a Courier by primary key."""
        stmt = select(Courier).where(Courier.id == courier_id)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        pagination: PaginationParams,
        filters: CourierFilterParams | None = None,
    ) -> tuple[Sequence[Courier], int]:
        """List couriers with optional filtering, sorting, and pagination."""
        stmt = select(Courier)
        if filters:
            if filters.zone_id is not None:
                stmt = stmt.where(Courier.zone_id == filters.zone_id)
            if filters.vehicle is not None:
                stmt = stmt.where(Courier.vehicle == filters.vehicle)
        return paginate_query(
            db=self.db,
            stmt=stmt,
            model=Courier,
            pagination=pagination,
            allowed_sort_fields=self.ALLOWED_SORT_FIELDS,
        )

    def update(self, courier: Courier, **fields: Any) -> Courier:
        """Apply field updates to an existing Courier entity."""
        for key, value in fields.items():
            setattr(courier, key, value)
        self.db.flush()
        self.db.refresh(courier)
        return courier

    def delete(self, courier: Courier) -> None:
        """Delete a Courier entity from the database."""
        self.db.delete(courier)
        self.db.flush()
