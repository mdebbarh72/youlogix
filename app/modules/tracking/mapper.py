"""Explicit mapping functions between StatusHistory ORM models and Pydantic schemas."""

from collections.abc import Sequence

from app.modules.tracking.models import StatusHistory
from app.modules.tracking.schemas import StatusHistoryCreate, StatusHistoryResponse
from app.shared.pagination import PaginatedResponse


def to_status_history_response(entry: StatusHistory) -> StatusHistoryResponse:
    """Map a StatusHistory ORM model to a StatusHistoryResponse schema."""
    return StatusHistoryResponse(
        id=entry.id,
        parcel_id=entry.parcel_id,
        old_status=entry.old_status,
        new_status=entry.new_status,
        created_at=entry.created_at,
    )


def to_status_history_list_response(
    entries: Sequence[StatusHistory],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[StatusHistoryResponse]:
    """Map a sequence of StatusHistory models to a paginated response."""
    return PaginatedResponse.create(
        items=[to_status_history_response(entry) for entry in entries],
        total=total,
        page=page,
        page_size=page_size,
    )


def to_status_history_model(data: StatusHistoryCreate) -> StatusHistory:
    """Map a StatusHistoryCreate schema to a StatusHistory ORM model."""
    return StatusHistory(
        parcel_id=data.parcel_id,
        old_status=data.old_status,
        new_status=data.new_status,
    )
