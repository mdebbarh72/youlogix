"""Business logic for parcel status history tracking."""

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.modules.parcels.repository import ParcelRepository
from app.modules.tracking.mapper import to_status_history_list_response
from app.modules.tracking.repository import StatusHistoryRepository
from app.modules.tracking.schemas import StatusHistoryResponse
from app.shared.pagination import PaginatedResponse, PaginationParams
from app.shared.users.models import User, UserRole


class TrackingService:
    """Service layer for reading parcel status history."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = StatusHistoryRepository(db)
        self.parcel_repo = ParcelRepository(db)

    def get_parcel_history(
        self,
        parcel_id: int,
        pagination: PaginationParams,
        current_user: User | None = None,
    ) -> PaginatedResponse[StatusHistoryResponse]:
        """List chronological status changes for a parcel."""
        parcel = self.parcel_repo.get_by_id(parcel_id)
        if not parcel:
            raise NotFoundError(f"Parcel {parcel_id} not found.")

        if current_user is not None:
            if (
                current_user.role == UserRole.CLIENT_EXPEDITEUR
                and parcel.client_id != current_user.id
            ):
                raise ForbiddenError("You can only view tracking for your own parcels.")
            if current_user.role == UserRole.LIVREUR and parcel.courier_id != current_user.id:
                raise ForbiddenError("You can only view tracking for parcels assigned to you.")

        entries, total = self.repo.list_by_parcel(parcel_id=parcel_id, pagination=pagination)
        return to_status_history_list_response(
            entries=entries,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
        )
