"""Business logic for delivery couriers."""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.core.logger import get_logger
from app.modules.couriers.mapper import (
    to_courier_list_response,
    to_courier_model,
    to_courier_response,
)
from app.modules.couriers.repository import CourierRepository
from app.modules.couriers.schemas import (
    CourierCreate,
    CourierFilterParams,
    CourierResponse,
    CourierUpdate,
)
from app.modules.zones.repository import ZoneRepository
from app.shared.pagination import PaginatedResponse, PaginationParams
from app.shared.users.models import User, UserRole

logger = get_logger(__name__)


class CourierService:
    """Service layer for delivery courier operations."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = CourierRepository(db)
        self.zone_repo = ZoneRepository(db)

    @staticmethod
    def _ensure_courier_access(courier_id: int, current_user: User | None) -> None:
        if (
            current_user is not None
            and current_user.role == UserRole.LIVREUR
            and current_user.id != courier_id
        ):
            raise ForbiddenError("You can only access your own courier profile.")

    def create_courier(self, data: CourierCreate) -> CourierResponse:
        """Create a new courier after verifying email uniqueness and zone existence."""
        if self.repo.get_by_email(data.email):
            raise ConflictError(f"User with email '{data.email}' already exists.")
        if not self.zone_repo.get_by_id(data.zone_id):
            raise NotFoundError(f"Zone {data.zone_id} not found.")

        courier = self.repo.create(to_courier_model(data))
        self.db.commit()
        logger.info(
            "courier_created courier_id=%s zone_id=%s vehicle=%s",
            courier.id,
            courier.zone_id,
            courier.vehicle,
        )
        return to_courier_response(courier)

    def get_courier(
        self,
        courier_id: int,
        current_user: User | None = None,
    ) -> CourierResponse:
        """Retrieve a courier by ID (enforcing ownership for LIVREUR)."""
        self._ensure_courier_access(courier_id, current_user)
        courier = self.repo.get_by_id(courier_id)
        if not courier:
            raise NotFoundError(f"Courier {courier_id} not found.")
        return to_courier_response(courier)

    def list_couriers(
        self,
        pagination: PaginationParams,
        filters: CourierFilterParams | None = None,
    ) -> PaginatedResponse[CourierResponse]:
        """List couriers with optional filtering, sorting, and pagination."""
        couriers, total = self.repo.list_paginated(pagination=pagination, filters=filters)
        return to_courier_list_response(
            couriers=couriers,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
        )

    def update_courier(self, courier_id: int, data: CourierUpdate) -> CourierResponse:
        """Update a courier's details or assigned zone."""
        courier = self.repo.get_by_id(courier_id)
        if not courier:
            raise NotFoundError(f"Courier {courier_id} not found.")

        updates = data.model_dump(exclude_unset=True)
        new_email = updates.get("email")
        if new_email and new_email != courier.email and self.repo.get_by_email(new_email):
            raise ConflictError(f"User with email '{new_email}' already exists.")

        new_zone_id = updates.get("zone_id")
        if new_zone_id is not None and not self.zone_repo.get_by_id(new_zone_id):
            raise NotFoundError(f"Zone {new_zone_id} not found.")

        updated = self.repo.update(courier, **updates)
        self.db.commit()
        logger.info("courier_updated courier_id=%s", courier_id)
        return to_courier_response(updated)

    def delete_courier(self, courier_id: int) -> None:
        """Delete a courier if no parcels are currently assigned."""
        courier = self.repo.get_by_id(courier_id)
        if not courier:
            raise NotFoundError(f"Courier {courier_id} not found.")
        if courier.courier_parcels:
            raise ConflictError(
                f"Cannot delete courier {courier_id} because parcels are assigned to them."
            )

        self.repo.delete(courier)
        self.db.commit()
        logger.info("courier_deleted courier_id=%s", courier_id)
