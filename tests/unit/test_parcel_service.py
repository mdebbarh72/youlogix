"""Unit tests for ParcelService with mocked repositories."""

from datetime import UTC, datetime
from unittest.mock import MagicMock

import pytest

from app.core.exceptions import (
    ForbiddenError,
    InvalidStatusTransitionError,
    NotFoundError,
)
from app.modules.parcels.models import Parcel, Status
from app.modules.parcels.schemas import (
    ParcelAssignCourier,
    ParcelCreate,
    ParcelFilterParams,
    ParcelStatusUpdate,
    ParcelUpdate,
)
from app.modules.parcels.service import ParcelService
from app.shared.pagination import PaginationParams
from app.shared.users.models import User, UserRole


def _build_parcel_service() -> ParcelService:
    db = MagicMock()
    service = ParcelService(db)
    service.repo = MagicMock()
    service.history_repo = MagicMock()
    service.client_repo = MagicMock()
    service.recipient_repo = MagicMock()
    service.courier_repo = MagicMock()
    service.zone_repo = MagicMock()
    return service


def _make_user(user_id: int, role: UserRole) -> User:
    return User(
        id=user_id,
        email=f"user{user_id}@example.com",
        password="hashed",
        role=role,
        is_active=True,
        created_at=datetime.now(UTC),
        first_name="Test",
        last_name="User",
        phone="0600000000",
    )


def _make_parcel(
    *,
    parcel_id: int = 1,
    status: Status = Status.created,
    client_id: int = 10,
    courier_id: int | None = None,
) -> Parcel:
    return Parcel(
        id=parcel_id,
        description="Electronics",
        weight=2.5,
        status=status,
        city="Casablanca",
        client_id=client_id,
        recipient_id=20,
        courier_id=courier_id,
        zone_id=1,
    )


def test_create_parcel_records_initial_history() -> None:
    service = _build_parcel_service()
    service.client_repo.get_by_id.return_value = MagicMock()
    service.recipient_repo.get_by_id.return_value = MagicMock()
    service.zone_repo.get_by_id.return_value = MagicMock()
    service.repo.create.return_value = _make_parcel(parcel_id=99)

    payload = ParcelCreate(
        description="Electronics",
        weight=2.5,
        city="Casablanca",
        client_id=10,
        recipient_id=20,
        zone_id=1,
    )
    res = service.create_parcel(payload, current_user=_make_user(10, UserRole.CLIENT_EXPEDITEUR))

    assert res.id == 99
    assert res.status == Status.created
    service.history_repo.create.assert_called_once()
    history_arg = service.history_repo.create.call_args[0][0]
    assert history_arg.old_status == Status.created
    assert history_arg.new_status == Status.created
    service.db.commit.assert_called_once()


def test_create_parcel_for_another_client_raises_forbidden() -> None:
    service = _build_parcel_service()
    payload = ParcelCreate(
        description="Books",
        weight=1.0,
        city="Rabat",
        client_id=10,
        recipient_id=20,
        zone_id=1,
    )
    with pytest.raises(ForbiddenError):
        service.create_parcel(payload, current_user=_make_user(99, UserRole.CLIENT_EXPEDITEUR))


def test_assign_courier_success_and_missing_parcel() -> None:
    service = _build_parcel_service()
    parcel = _make_parcel(parcel_id=1)
    service.repo.get_by_id.return_value = parcel
    service.courier_repo.get_by_id.return_value = MagicMock()
    service.repo.update.return_value = _make_parcel(parcel_id=1, courier_id=5)

    res = service.assign_courier(1, ParcelAssignCourier(courier_id=5))
    assert res.courier_id == 5

    service.repo.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        service.assign_courier(999, ParcelAssignCourier(courier_id=5))


def test_status_transitions_valid_and_invalid() -> None:
    service = _build_parcel_service()
    courier = _make_user(5, UserRole.LIVREUR)

    parcel = _make_parcel(parcel_id=1, status=Status.created, courier_id=5)
    service.repo.get_by_id.return_value = parcel
    service.repo.update.return_value = _make_parcel(parcel_id=1, status=Status.collected, courier_id=5)

    res = service.update_status(1, ParcelStatusUpdate(status=Status.collected), current_user=courier)
    assert res.status == Status.collected
    service.history_repo.create.assert_called_once()

    # Invalid transition: created -> delivered
    with pytest.raises(InvalidStatusTransitionError):
        service.update_status(1, ParcelStatusUpdate(status=Status.delivered), current_user=courier)

    # Wrong courier
    other_courier = _make_user(6, UserRole.LIVREUR)
    with pytest.raises(ForbiddenError):
        service.update_status(
            1, ParcelStatusUpdate(status=Status.collected), current_user=other_courier
        )


def test_list_parcels_isolates_by_role() -> None:
    service = _build_parcel_service()
    service.repo.list_paginated.return_value = ([], 0)

    client = _make_user(10, UserRole.CLIENT_EXPEDITEUR)
    service.list_parcels(PaginationParams(), ParcelFilterParams(), current_user=client)
    passed_filters = service.repo.list_paginated.call_args.kwargs["filters"]
    assert passed_filters.client_id == 10

    courier = _make_user(5, UserRole.LIVREUR)
    service.list_parcels(PaginationParams(), ParcelFilterParams(), current_user=courier)
    passed_filters = service.repo.list_paginated.call_args.kwargs["filters"]
    assert passed_filters.courier_id == 5


def test_get_public_status_and_update_delete() -> None:
    service = _build_parcel_service()
    parcel = _make_parcel(parcel_id=1, status=Status.in_transit)
    service.repo.get_by_id.return_value = parcel
    history_entry = MagicMock(created_at=datetime(2026, 12, 24, 10, 0, tzinfo=UTC))
    service.history_repo.list_by_parcel.return_value = ([history_entry], 1)

    public_res = service.get_public_status(1)
    assert public_res.status == Status.in_transit
    assert public_res.city == "Casablanca"
    assert public_res.last_updated == history_entry.created_at

    service.repo.update.return_value = parcel
    service.update_parcel(1, ParcelUpdate(city="Rabat"))
    service.delete_parcel(1)
    service.repo.delete.assert_called_once_with(parcel)
