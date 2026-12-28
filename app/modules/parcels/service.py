"""Business logic for parcels."""

from sqlalchemy.orm import Session

from app.core.exceptions import (
    ForbiddenError,
    InvalidStatusTransitionError,
    NotFoundError,
)
from app.core.logger import get_logger
from app.modules.clients.repository import ClientRepository
from app.modules.couriers.repository import CourierRepository
from app.modules.parcels.mapper import (
    to_parcel_list_response,
    to_parcel_model,
    to_parcel_response,
)
from app.modules.parcels.models import Parcel, Status
from app.modules.parcels.repository import ParcelRepository
from app.modules.parcels.schemas import (
    ParcelAssignCourier,
    ParcelCreate,
    ParcelFilterParams,
    ParcelResponse,
    ParcelStatusUpdate,
    ParcelUpdate,
    PublicParcelStatusResponse,
)
from app.modules.recipients.repository import RecipientRepository
from app.modules.tracking.mapper import to_status_history_model
from app.modules.tracking.repository import StatusHistoryRepository
from app.modules.tracking.schemas import StatusHistoryCreate
from app.modules.zones.repository import ZoneRepository
from app.shared.pagination import PaginatedResponse, PaginationParams
from app.shared.users.models import User, UserRole

logger = get_logger(__name__)

ALLOWED_TRANSITIONS: dict[Status, set[Status]] = {
    Status.created: {Status.collected},
    Status.collected: {Status.in_stock},
    Status.in_stock: {Status.in_transit},
    Status.in_transit: {Status.delivered},
    Status.delivered: set(),
}


class ParcelService:
    """Service layer for parcel lifecycle operations."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ParcelRepository(db)
        self.history_repo = StatusHistoryRepository(db)
        self.client_repo = ClientRepository(db)
        self.recipient_repo = RecipientRepository(db)
        self.courier_repo = CourierRepository(db)
        self.zone_repo = ZoneRepository(db)

    def _validate_references(
        self,
        *,
        client_id: int | None = None,
        recipient_id: int | None = None,
        zone_id: int | None = None,
        courier_id: int | None = None,
    ) -> None:
        if client_id is not None and not self.client_repo.get_by_id(client_id):
            raise NotFoundError(f"Client {client_id} not found.")
        if recipient_id is not None and not self.recipient_repo.get_by_id(recipient_id):
            raise NotFoundError(f"Recipient {recipient_id} not found.")
        if zone_id is not None and not self.zone_repo.get_by_id(zone_id):
            raise NotFoundError(f"Zone {zone_id} not found.")
        if courier_id is not None and not self.courier_repo.get_by_id(courier_id):
            raise NotFoundError(f"Courier {courier_id} not found.")

    @staticmethod
    def _ensure_parcel_read_access(parcel: Parcel, current_user: User | None) -> None:
        if current_user is None:
            return
        if current_user.role == UserRole.CLIENT_EXPEDITEUR and parcel.client_id != current_user.id:
            raise ForbiddenError("You can only access your own parcels.")
        if current_user.role == UserRole.LIVREUR and parcel.courier_id != current_user.id:
            raise ForbiddenError("You can only access parcels assigned to you.")

    def create_parcel(
        self,
        data: ParcelCreate,
        current_user: User | None = None,
    ) -> ParcelResponse:
        """Create a parcel and record its initial status history entry."""
        if current_user is not None and current_user.role == UserRole.CLIENT_EXPEDITEUR:
            if data.client_id != current_user.id:
                raise ForbiddenError("You can only create parcels for your own account.")
            if data.courier_id is not None:
                raise ForbiddenError("Only a manager can assign a courier.")

        self._validate_references(
            client_id=data.client_id,
            recipient_id=data.recipient_id,
            zone_id=data.zone_id,
            courier_id=data.courier_id,
        )

        parcel = self.repo.create(to_parcel_model(data))
        self.history_repo.create(
            to_status_history_model(
                StatusHistoryCreate(
                    parcel_id=parcel.id,
                    old_status=Status.created,
                    new_status=Status.created,
                )
            )
        )
        self.db.commit()
        logger.info(
            "parcel_created parcel_id=%s client_id=%s zone_id=%s",
            parcel.id,
            parcel.client_id,
            parcel.zone_id,
        )
        return to_parcel_response(parcel)

    def get_parcel(
        self,
        parcel_id: int,
        current_user: User | None = None,
    ) -> ParcelResponse:
        """Retrieve a parcel by ID (enforcing ownership for clients and couriers)."""
        parcel = self.repo.get_by_id(parcel_id)
        if not parcel:
            raise NotFoundError(f"Parcel {parcel_id} not found.")
        self._ensure_parcel_read_access(parcel, current_user)
        return to_parcel_response(parcel)

    def get_public_status(self, parcel_id: int) -> PublicParcelStatusResponse:
        """Retrieve non-sensitive public status info for a parcel."""
        parcel = self.repo.get_by_id(parcel_id)
        if not parcel:
            raise NotFoundError(f"Parcel {parcel_id} not found.")

        entries, _ = self.history_repo.list_by_parcel(
            parcel_id=parcel_id,
            pagination=PaginationParams(
                page=1,
                page_size=1,
                sort_by="created_at",
                sort_order="desc",
            ),
        )
        last_updated = entries[0].created_at if entries else None
        return PublicParcelStatusResponse(
            status=parcel.status,
            last_updated=last_updated,
            city=parcel.city,
        )

    def list_parcels(
        self,
        pagination: PaginationParams,
        filters: ParcelFilterParams | None = None,
        current_user: User | None = None,
    ) -> PaginatedResponse[ParcelResponse]:
        """List parcels with filtering, search, sorting, and pagination."""
        effective_filters = filters.model_copy() if filters else ParcelFilterParams()
        if current_user is not None:
            if current_user.role == UserRole.CLIENT_EXPEDITEUR:
                effective_filters.client_id = current_user.id
            elif current_user.role == UserRole.LIVREUR:
                effective_filters.courier_id = current_user.id

        parcels, total = self.repo.list_paginated(
            pagination=pagination,
            filters=effective_filters,
        )
        return to_parcel_list_response(
            parcels=parcels,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
        )

    def update_parcel(self, parcel_id: int, data: ParcelUpdate) -> ParcelResponse:
        """Update parcel metadata (not status)."""
        parcel = self.repo.get_by_id(parcel_id)
        if not parcel:
            raise NotFoundError(f"Parcel {parcel_id} not found.")

        updates = data.model_dump(exclude_unset=True)
        self._validate_references(
            client_id=updates.get("client_id"),
            recipient_id=updates.get("recipient_id"),
            zone_id=updates.get("zone_id"),
        )

        updated = self.repo.update(parcel, **updates)
        self.db.commit()
        logger.info("parcel_updated parcel_id=%s", parcel_id)
        return to_parcel_response(updated)

    def assign_courier(self, parcel_id: int, data: ParcelAssignCourier) -> ParcelResponse:
        """Assign a courier to a parcel."""
        parcel = self.repo.get_by_id(parcel_id)
        if not parcel:
            raise NotFoundError(f"Parcel {parcel_id} not found.")
        self._validate_references(courier_id=data.courier_id)

        updated = self.repo.update(parcel, courier_id=data.courier_id)
        self.db.commit()
        logger.info("courier_assigned parcel_id=%s courier_id=%s", parcel_id, data.courier_id)
        return to_parcel_response(updated)

    def update_status(
        self,
        parcel_id: int,
        data: ParcelStatusUpdate,
        current_user: User | None = None,
    ) -> ParcelResponse:
        """Transition a parcel to a new status and log it in StatusHistory."""
        parcel = self.repo.get_by_id(parcel_id)
        if not parcel:
            raise NotFoundError(f"Parcel {parcel_id} not found.")

        if (
            current_user is not None
            and current_user.role == UserRole.LIVREUR
            and parcel.courier_id != current_user.id
        ):
            raise ForbiddenError("You can only update the status of parcels assigned to you.")

        old_status = parcel.status
        new_status = data.status
        if new_status not in ALLOWED_TRANSITIONS[old_status]:
            raise InvalidStatusTransitionError(
                f"Cannot transition parcel from '{old_status}' to '{new_status}'."
            )

        updated = self.repo.update(parcel, status=new_status)
        self.history_repo.create(
            to_status_history_model(
                StatusHistoryCreate(
                    parcel_id=parcel.id,
                    old_status=old_status,
                    new_status=new_status,
                )
            )
        )
        self.db.commit()
        logger.info(
            "parcel_status_changed parcel_id=%s old_status=%s new_status=%s",
            parcel_id,
            old_status,
            new_status,
        )
        return to_parcel_response(updated)

    def delete_parcel(self, parcel_id: int) -> None:
        """Delete a parcel (cascades to status_histories)."""
        parcel = self.repo.get_by_id(parcel_id)
        if not parcel:
            raise NotFoundError(f"Parcel {parcel_id} not found.")

        self.repo.delete(parcel)
        self.db.commit()
        logger.info("parcel_deleted parcel_id=%s", parcel_id)
