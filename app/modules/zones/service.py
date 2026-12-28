"""Business logic service for zones."""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.logger import get_logger
from app.modules.zones.mapper import to_zone_list_response, to_zone_model, to_zone_response
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate, ZoneResponse
from app.shared.pagination import PaginatedResponse, PaginationParams

logger = get_logger(__name__)

class ZoneService:

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ZoneRepository(db)

    def create_zone(self, data: ZoneCreate) -> ZoneResponse:

        if self.repo.get_by_zip_code(data.zip_code):
            raise ConflictError(f"Zone with zip_code '{data.zip_code}' already exists.")
        
        zone = self.repo.create(to_zone_model(data))
        self.db.commit()
        
        logger.info("zone_created zone_id=%s zip_code=%s", zone.id, zone.zip_code)
        
        return to_zone_response(zone)

    def get_zone(self, zone_id:int) -> ZoneResponse:

        zone = self.repo.get_by_id(zone_id)

        if not zone :
            raise NotFoundError(f"Zone {zone_id} not found")

        return to_zone_response(zone)

    def list_zones(
        self,
        pagination: PaginationParams,
        search: str | None = None,
    ) -> PaginatedResponse[ZoneResponse]:
        
        zones, total  = self.repo.list_paginated(pagination=pagination, search = search)

        return to_zone_list_response(
            zones = zones,
            total = total,
            page = pagination.page,
            page_size = pagination.page_size
        )

    def update_zone(self, zone_id: int, data: ZoneUpdate) -> ZoneResponse:

        zone = self.repo.get_by_id(zone_id)
        if not zone :
            raise NotFoundError(f"zone {zone_id} not found")

        updates = data.model_dump(exclude_unset=True)
        new_zip = updates.get("zip_code")
        if new_zip and new_zip != zone.zip_code and self.repo.get_by_zip_code(new_zip):
            raise ConflictError(f"Zone with zip_code '{new_zip}' already exists")

        updated = self.repo.update(zone, **updates)
        self.db.commit()

        logger.info("zone_updated zone_id=%s", zone_id)
        return to_zone_response(updated)

    def delete_zone(self, zone_id: int) -> None:
        zone = self.repo.get_by_id(zone_id)
        if not zone:
            raise NotFoundError(f"zone {zone_id} not found.")
        if zone.couriers or zone.parcels:
            raise ConflictError(
                f"cannot delete zone { zone_id } because couriers or parcels are assigned to it."
            )
        self.repo.delete(zone)
        self.db.commit()
        logger.info("zone_deleted zone_id=%s", zone_id)