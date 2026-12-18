"""SQLAlchemy repository for parcel recipients."""

from collections.abc import Sequence
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.recipients.models import Recipient
from app.shared.pagination import PaginationParams, paginate_query


class RecipientRepository:
    """Data access layer for Recipient entities."""

    ALLOWED_SORT_FIELDS = {"id", "last_name", "first_name", "email"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, recipient: Recipient) -> Recipient:
        """Persist a new Recipient entity in the current transaction."""
        self.db.add(recipient)
        self.db.flush()
        self.db.refresh(recipient)
        return recipient

    def get_by_id(self, recipient_id: int) -> Recipient | None:
        """Retrieve a Recipient by primary key."""
        stmt = select(Recipient).where(Recipient.id == recipient_id)
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> Recipient | None:
        """Retrieve a Recipient by email address."""
        stmt = select(Recipient).where(Recipient.email == email)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        pagination: PaginationParams,
        search: str | None = None,
    ) -> tuple[Sequence[Recipient], int]:
        """List recipients with optional search, sorting, and pagination."""
        stmt = select(Recipient)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Recipient.first_name.ilike(pattern),
                    Recipient.last_name.ilike(pattern),
                    Recipient.email.ilike(pattern),
                )
            )
        return paginate_query(
            db=self.db,
            stmt=stmt,
            model=Recipient,
            pagination=pagination,
            allowed_sort_fields=self.ALLOWED_SORT_FIELDS,
        )

    def update(self, recipient: Recipient, **fields: Any) -> Recipient:
        """Apply field updates to an existing Recipient entity."""
        for key, value in fields.items():
            setattr(recipient, key, value)
        self.db.flush()
        self.db.refresh(recipient)
        return recipient

    def delete(self, recipient: Recipient) -> None:
        """Delete a Recipient entity from the database."""
        self.db.delete(recipient)
        self.db.flush()
