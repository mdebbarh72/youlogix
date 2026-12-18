"""SQLAlchemy repository for parcels."""

from collections.abc import Sequence
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.parcels.models import Parcel
from app.modules.parcels.schemas import ParcelFilterParams
from app.shared.pagination import PaginationParams, paginate_query


class ParcelRepository:
    """Data access layer for Parcel entities."""

    ALLOWED_SORT_FIELDS = {
        "id",
        "weight",
        "status",
        "city",
        "zone_id",
        "client_id",
        "recipient_id",
        "courier_id",
    }

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, parcel: Parcel) -> Parcel:
        """Persist a new Parcel entity in the current transaction."""
        self.db.add(parcel)
        self.db.flush()
        self.db.refresh(parcel)
        return parcel

    def get_by_id(self, parcel_id: int) -> Parcel | None:
        """Retrieve a Parcel by primary key."""
        stmt = select(Parcel).where(Parcel.id == parcel_id)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        pagination: PaginationParams,
        filters: ParcelFilterParams | None = None,
    ) -> tuple[Sequence[Parcel], int]:
        """List parcels with optional filtering, search, sorting, and pagination."""
        stmt = select(Parcel)
        if filters:
            if filters.status is not None:
                stmt = stmt.where(Parcel.status == filters.status)
            if filters.zone_id is not None:
                stmt = stmt.where(Parcel.zone_id == filters.zone_id)
            if filters.city is not None:
                stmt = stmt.where(Parcel.city.ilike(f"%{filters.city}%"))
            if filters.client_id is not None:
                stmt = stmt.where(Parcel.client_id == filters.client_id)
            if filters.recipient_id is not None:
                stmt = stmt.where(Parcel.recipient_id == filters.recipient_id)
            if filters.courier_id is not None:
                stmt = stmt.where(Parcel.courier_id == filters.courier_id)
            if filters.search:
                pattern = f"%{filters.search}%"
                stmt = stmt.where(
                    or_(
                        Parcel.description.ilike(pattern),
                        Parcel.city.ilike(pattern),
                    )
                )
        return paginate_query(
            db=self.db,
            stmt=stmt,
            model=Parcel,
            pagination=pagination,
            allowed_sort_fields=self.ALLOWED_SORT_FIELDS,
        )

    def update(self, parcel: Parcel, **fields: Any) -> Parcel:
        """Apply field updates to an existing Parcel entity."""
        for key, value in fields.items():
            setattr(parcel, key, value)
        self.db.flush()
        self.db.refresh(parcel)
        return parcel

    def delete(self, parcel: Parcel) -> None:
        """Delete a Parcel entity from the database."""
        self.db.delete(parcel)
        self.db.flush()
