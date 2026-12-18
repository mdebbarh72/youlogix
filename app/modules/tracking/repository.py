"""SQLAlchemy repository for parcel status history tracking."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.tracking.models import StatusHistory
from app.shared.pagination import PaginationParams, paginate_query


class StatusHistoryRepository:
    """Data access layer for StatusHistory entities."""

    ALLOWED_SORT_FIELDS = {"id", "created_at", "old_status", "new_status", "parcel_id"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, entry: StatusHistory) -> StatusHistory:
        """Persist a new StatusHistory entry in the current transaction."""
        self.db.add(entry)
        self.db.flush()
        self.db.refresh(entry)
        return entry

    def get_by_id(self, entry_id: int) -> StatusHistory | None:
        """Retrieve a StatusHistory entry by primary key."""
        stmt = select(StatusHistory).where(StatusHistory.id == entry_id)
        return self.db.scalar(stmt)

    def list_by_parcel(
        self,
        parcel_id: int,
        pagination: PaginationParams,
    ) -> tuple[Sequence[StatusHistory], int]:
        """List status history entries for a specific parcel."""
        stmt = select(StatusHistory).where(StatusHistory.parcel_id == parcel_id)
        return paginate_query(
            db=self.db,
            stmt=stmt,
            model=StatusHistory,
            pagination=pagination,
            allowed_sort_fields=self.ALLOWED_SORT_FIELDS,
            default_sort_field="created_at",
        )
