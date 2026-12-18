"""SQLAlchemy repository for delivery zones."""

from collections.abc import Sequence
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.zones.models import Zone
from app.shared.pagination import PaginationParams, paginate_query


class ZoneRepository:
    """Data access layer for Zone entities."""

    ALLOWED_SORT_FIELDS = {"id", "name", "zip_code"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, zone: Zone) -> Zone:
        """Persist a new Zone entity in the current transaction."""
        self.db.add(zone)
        self.db.flush()
        self.db.refresh(zone)
        return zone

    def get_by_id(self, zone_id: int) -> Zone | None:
        """Retrieve a Zone by primary key."""
        stmt = select(Zone).where(Zone.id == zone_id)
        return self.db.scalar(stmt)

    def get_by_zip_code(self, zip_code: str) -> Zone | None:
        """Retrieve a Zone by postal/zip code."""
        stmt = select(Zone).where(Zone.zip_code == zip_code)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        pagination: PaginationParams,
        search: str | None = None,
    ) -> tuple[Sequence[Zone], int]:
        """List zones with optional search, sorting, and pagination."""
        stmt = select(Zone)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Zone.name.ilike(pattern),
                    Zone.zip_code.ilike(pattern),
                )
            )
        return paginate_query(
            db=self.db,
            stmt=stmt,
            model=Zone,
            pagination=pagination,
            allowed_sort_fields=self.ALLOWED_SORT_FIELDS,
        )

    def update(self, zone: Zone, **fields: Any) -> Zone:
        """Apply field updates to an existing Zone entity."""
        for key, value in fields.items():
            setattr(zone, key, value)
        self.db.flush()
        self.db.refresh(zone)
        return zone

    def delete(self, zone: Zone) -> None:
        """Delete a Zone entity from the database."""
        self.db.delete(zone)
        self.db.flush()
