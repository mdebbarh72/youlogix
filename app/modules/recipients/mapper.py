"""Explicit mapping functions between Recipient ORM models and Pydantic schemas."""

from collections.abc import Sequence

from app.modules.recipients.models import Recipient
from app.modules.recipients.schemas import RecipientCreate, RecipientResponse
from app.shared.pagination import PaginatedResponse


def to_recipient_response(recipient: Recipient) -> RecipientResponse:
    """Map a Recipient ORM model to a RecipientResponse schema."""
    return RecipientResponse(
        id=recipient.id,
        user_type=recipient.user_type,
        last_name=recipient.last_name,
        first_name=recipient.first_name,
        phone=recipient.phone,
        email=recipient.email,
        address=recipient.address,
    )


def to_recipient_list_response(
    recipients: Sequence[Recipient],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[RecipientResponse]:
    """Map a sequence of Recipient models to a paginated response."""
    return PaginatedResponse.create(
        items=[to_recipient_response(recipient) for recipient in recipients],
        total=total,
        page=page,
        page_size=page_size,
    )


def to_recipient_model(data: RecipientCreate, password_hash: str) -> Recipient:
    """Map a RecipientCreate schema to a Recipient ORM model."""
    return Recipient(
        last_name=data.last_name,
        first_name=data.first_name,
        phone=data.phone,
        email=data.email,
        address=data.address,
        password=password_hash,
    )
