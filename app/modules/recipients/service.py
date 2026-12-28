"""Business logic for parcel recipients."""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.logger import get_logger
from app.modules.recipients.mapper import (
    to_recipient_list_response,
    to_recipient_model,
    to_recipient_response,
)
from app.modules.recipients.repository import RecipientRepository
from app.modules.recipients.schemas import (
    RecipientCreate,
    RecipientResponse,
    RecipientUpdate,
)
from app.shared.pagination import PaginatedResponse, PaginationParams

logger = get_logger(__name__)


class RecipientService:
    """Service layer for recipient operations."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = RecipientRepository(db)

    def create_recipient(self, data: RecipientCreate) -> RecipientResponse:
        """Create a new recipient if email is unique."""
        if self.repo.get_by_email(data.email):
            raise ConflictError(f"Recipient with email '{data.email}' already exists.")

        recipient = self.repo.create(to_recipient_model(data))
        self.db.commit()
        logger.info("recipient_created recipient_id=%s email=%s", recipient.id, recipient.email)
        return to_recipient_response(recipient)

    def get_recipient(self, recipient_id: int) -> RecipientResponse:
        """Retrieve a recipient by ID."""
        recipient = self.repo.get_by_id(recipient_id)
        if not recipient:
            raise NotFoundError(f"Recipient {recipient_id} not found.")
        return to_recipient_response(recipient)

    def list_recipients(
        self,
        pagination: PaginationParams,
        search: str | None = None,
    ) -> PaginatedResponse[RecipientResponse]:
        """List recipients with pagination, sorting, and optional search."""
        recipients, total = self.repo.list_paginated(pagination=pagination, search=search)
        return to_recipient_list_response(
            recipients=recipients,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
        )

    def update_recipient(
        self,
        recipient_id: int,
        data: RecipientUpdate,
    ) -> RecipientResponse:
        """Update an existing recipient."""
        recipient = self.repo.get_by_id(recipient_id)
        if not recipient:
            raise NotFoundError(f"Recipient {recipient_id} not found.")

        updates = data.model_dump(exclude_unset=True)
        new_email = updates.get("email")
        if new_email and new_email != recipient.email and self.repo.get_by_email(new_email):
            raise ConflictError(f"Recipient with email '{new_email}' already exists.")

        updated = self.repo.update(recipient, **updates)
        self.db.commit()
        logger.info("recipient_updated recipient_id=%s", recipient_id)
        return to_recipient_response(updated)

    def delete_recipient(self, recipient_id: int) -> None:
        """Delete a recipient if they have no associated parcels."""
        recipient = self.repo.get_by_id(recipient_id)
        if not recipient:
            raise NotFoundError(f"Recipient {recipient_id} not found.")
        if recipient.parcels:
            raise ConflictError(
                f"Cannot delete recipient {recipient_id} because they have associated parcels."
            )

        self.repo.delete(recipient)
        self.db.commit()
        logger.info("recipient_deleted recipient_id=%s", recipient_id)
