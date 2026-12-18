"""Shared pagination and sorting utilities."""

from collections.abc import Sequence
from enum import StrEnum
from math import ceil
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field
from sqlalchemy import Select, asc, desc, func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import UnaryExpression

T = TypeVar("T")
ModelT = TypeVar("ModelT")


class SortOrder(StrEnum):
    """Supported sort directions."""

    asc = "asc"
    desc = "desc"


class PaginationParams(BaseModel):
    """Query parameters for paginated and sorted list endpoints."""

    page: int = Field(default=1, ge=1, description="Page number (1-indexed)")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")
    sort_by: str = Field(default="id", description="Field name to sort by")
    sort_order: SortOrder = Field(default=SortOrder.asc, description="Sort direction")

    @property
    def offset(self) -> int:
        """Calculate SQL offset from page and page_size."""
        return (self.page - 1) * self.page_size


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated response wrapper."""

    items: list[T]
    total: int = Field(ge=0, description="Total number of matching records")
    page: int = Field(ge=1, description="Current page number")
    page_size: int = Field(ge=1, description="Number of items per page")
    total_pages: int = Field(ge=0, description="Total number of pages")

    @classmethod
    def create(
        cls,
        items: list[T],
        total: int,
        page: int,
        page_size: int,
    ) -> "PaginatedResponse[T]":
        """Build a PaginatedResponse calculating total_pages."""
        total_pages = ceil(total / page_size) if total > 0 else 0
        return cls(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )


def build_order_by(
    model: type[Any],
    sort_by: str,
    sort_order: SortOrder = SortOrder.asc,
    allowed_fields: set[str] | None = None,
    default_field: str = "id",
) -> UnaryExpression[Any]:
    """Resolve a safe SQLAlchemy ORDER BY expression for a model."""
    field_name = sort_by if (allowed_fields is None or sort_by in allowed_fields) else default_field
    column = getattr(model, field_name, None)
    if column is None:
        column = getattr(model, default_field)
    return desc(column) if sort_order == SortOrder.desc else asc(column)


def paginate_query(
    db: Session,
    stmt: Select[tuple[ModelT]],
    model: type[ModelT],
    pagination: PaginationParams,
    allowed_sort_fields: set[str] | None = None,
    default_sort_field: str = "id",
) -> tuple[Sequence[ModelT], int]:
    """Execute a paginated and sorted SQLAlchemy select query."""
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.scalar(count_stmt) or 0

    order_by = build_order_by(
        model=model,
        sort_by=pagination.sort_by,
        sort_order=pagination.sort_order,
        allowed_fields=allowed_sort_fields,
        default_field=default_sort_field,
    )
    items = db.scalars(
        stmt.order_by(order_by).offset(pagination.offset).limit(pagination.page_size)
    ).all()
    return items, total
