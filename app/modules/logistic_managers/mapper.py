"""Explicit ORM-to-Pydantic mappers for logistic managers."""

from collections.abc import Sequence

from app.modules.logistic_managers.schemas import LogisticManagerResponse
from app.shared.pagination import PaginatedResponse
from app.shared.users.models import User


def to_logistic_manager_response(manager: User) -> LogisticManagerResponse:
    """Map a User (GESTIONNAIRE) ORM model to LogisticManagerResponse."""
    return LogisticManagerResponse(
        id=manager.id,
        email=manager.email,
        role=manager.role,
        is_active=manager.is_active,
        created_at=manager.created_at,
        last_name=manager.last_name,
        first_name=manager.first_name,
        phone=manager.phone,
    )


def to_logistic_manager_list_response(
    managers: Sequence[User],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[LogisticManagerResponse]:
    """Map a sequence of manager User models to a paginated response."""
    return PaginatedResponse.create(
        items=[to_logistic_manager_response(manager) for manager in managers],
        total=total,
        page=page,
        page_size=page_size,
    )
