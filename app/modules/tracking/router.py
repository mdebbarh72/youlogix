"""FastAPI routes for parcel status history tracking."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.dependencies import CurrentUser, DbSession
from app.modules.tracking.schemas import StatusHistoryResponse
from app.modules.tracking.service import TrackingService
from app.shared.pagination import PaginatedResponse, PaginationParams

router = APIRouter(prefix="/tracking", tags=["Tracking"])


def get_tracking_service(db: DbSession) -> TrackingService:
    """Dependency provider for TrackingService."""
    return TrackingService(db)


TrackingServiceDep = Annotated[TrackingService, Depends(get_tracking_service)]


@router.get("/parcels/{parcel_id}", response_model=PaginatedResponse[StatusHistoryResponse])
def get_parcel_history(
    parcel_id: int,
    service: TrackingServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    current_user: CurrentUser,
) -> PaginatedResponse[StatusHistoryResponse]:
    """Retrieve the chronological status history for a parcel."""
    return service.get_parcel_history(
        parcel_id=parcel_id,
        pagination=pagination,
        current_user=current_user,
    )
