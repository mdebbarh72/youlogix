"""Business logic for logistic managers (read & profile update only)."""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.logger import get_logger
from app.modules.logistic_managers.mapper import (
    to_logistic_manager_list_response,
    to_logistic_manager_response,
)
from app.modules.logistic_managers.repository import LogisticManagerRepository
from app.modules.logistic_managers.schemas import (
    LogisticManagerResponse,
    LogisticManagerUpdate,
)
from app.shared.pagination import PaginatedResponse, PaginationParams

logger = get_logger(__name__)


class LogisticManagerService:
    """Service layer for logistic manager read and profile update operations."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = LogisticManagerRepository(db)

    def get_manager(self, manager_id: int) -> LogisticManagerResponse:
        """Retrieve a logistic manager by ID."""
        manager = self.repo.get_by_id(manager_id)
        if not manager:
            raise NotFoundError(f"Logistic manager {manager_id} not found.")
        return to_logistic_manager_response(manager)

    def list_managers(
        self,
        pagination: PaginationParams,
        search: str | None = None,
    ) -> PaginatedResponse[LogisticManagerResponse]:
        """List logistic managers with pagination, sorting, and optional search."""
        managers, total = self.repo.list_paginated(pagination=pagination, search=search)
        return to_logistic_manager_list_response(
            managers=managers,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
        )

    def update_manager(
        self,
        manager_id: int,
        data: LogisticManagerUpdate,
    ) -> LogisticManagerResponse:
        """Update an existing logistic manager's profile."""
        manager = self.repo.get_by_id(manager_id)
        if not manager:
            raise NotFoundError(f"Logistic manager {manager_id} not found.")

        updates = data.model_dump(exclude_unset=True)
        new_email = updates.get("email")
        if new_email and new_email != manager.email and self.repo.get_by_email(new_email):
            raise ConflictError(f"Logistic manager with email '{new_email}' already exists.")

        updated = self.repo.update(manager, **updates)
        self.db.commit()
        logger.info("logistic_manager_updated manager_id=%s", manager_id)
        return to_logistic_manager_response(updated)
