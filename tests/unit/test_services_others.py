"""Unit tests for ClientService, CourierService, LogisticManagerService, RecipientService, TrackingService, ZoneService."""

from datetime import UTC, datetime
from unittest.mock import MagicMock

import pytest

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.modules.clients.schemas import ClientCreate, ClientUpdate
from app.modules.clients.service import ClientService
from app.modules.couriers.schemas import CourierCreate, CourierUpdate
from app.modules.couriers.service import CourierService
from app.modules.logistic_managers.schemas import LogisticManagerUpdate
from app.modules.logistic_managers.service import LogisticManagerService
from app.modules.recipients.schemas import RecipientCreate, RecipientUpdate
from app.modules.recipients.service import RecipientService
from app.modules.tracking.service import TrackingService
from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate
from app.modules.zones.service import ZoneService
from app.shared.pagination import PaginationParams
from app.shared.users.models import User, UserRole, VehicleType


def _user(uid: int, role: UserRole, email: str = "u@example.com") -> User:
    return User(
        id=uid,
        email=email,
        password="hash",
        role=role,
        is_active=True,
        created_at=datetime.now(UTC),
        first_name="First",
        last_name="Last",
        phone="0600000000",
        address="Addr",
        vehicle=VehicleType.car if role == UserRole.LIVREUR else None,
        zone_id=1 if role == UserRole.LIVREUR else None,
    )


def test_client_service_crud_and_ownership() -> None:
    db = MagicMock()
    svc = ClientService(db)
    svc.repo = MagicMock()

    c = _user(1, UserRole.CLIENT_EXPEDITEUR, "c@example.com")
    svc.repo.get_by_email.return_value = None
    svc.repo.create.return_value = c
    res = svc.create_client(
        ClientCreate(
            first_name="First",
            last_name="Last",
            phone="0600000000",
            email="c@example.com",
            address="Addr",
            password="Password123!",
        )
    )
    assert res.id == 1

    svc.repo.get_by_email.return_value = c
    with pytest.raises(ConflictError):
        svc.create_client(
            ClientCreate(
                first_name="First",
                last_name="Last",
                phone="0600000000",
                email="c@example.com",
                address="Addr",
                password="Password123!",
            )
        )

    svc.repo.get_by_id.return_value = c
    assert svc.get_client(1, current_user=c).id == 1
    with pytest.raises(ForbiddenError):
        svc.get_client(1, current_user=_user(2, UserRole.CLIENT_EXPEDITEUR))

    svc.repo.list_paginated.return_value = ([c], 1)
    assert svc.list_clients(PaginationParams()).total == 1

    svc.repo.update.return_value = c
    svc.update_client(1, ClientUpdate(first_name="New"), current_user=c)
    c.client_parcels = []
    svc.delete_client(1)
    svc.repo.delete.assert_called_once_with(c)


def test_courier_service_crud_and_ownership() -> None:
    db = MagicMock()
    svc = CourierService(db)
    svc.repo = MagicMock()
    svc.zone_repo = MagicMock()

    courier = _user(2, UserRole.LIVREUR, "l@example.com")
    svc.repo.get_by_email.return_value = None
    svc.zone_repo.get_by_id.return_value = MagicMock()
    svc.repo.create.return_value = courier
    res = svc.create_courier(
        CourierCreate(
            first_name="First",
            last_name="Last",
            phone="0600000000",
            email="l@example.com",
            vehicle=VehicleType.car,
            zone_id=1,
            password="Password123!",
        )
    )
    assert res.id == 2

    svc.repo.get_by_id.return_value = courier
    assert svc.get_courier(2, current_user=courier).id == 2
    with pytest.raises(ForbiddenError):
        svc.get_courier(2, current_user=_user(9, UserRole.LIVREUR))

    svc.repo.list_paginated.return_value = ([courier], 1)
    assert svc.list_couriers(PaginationParams()).total == 1

    svc.repo.update.return_value = courier
    svc.update_courier(2, CourierUpdate(zone_id=1))
    courier.courier_parcels = []
    svc.delete_courier(2)
    svc.repo.delete.assert_called_once_with(courier)


def test_manager_recipient_tracking_zone_services() -> None:
    db = MagicMock()

    # Manager
    m_svc = LogisticManagerService(db)
    m_svc.repo = MagicMock()
    mgr = _user(3, UserRole.GESTIONNAIRE, "m@example.com")
    m_svc.repo.get_by_id.return_value = mgr
    m_svc.repo.list_paginated.return_value = ([mgr], 1)
    m_svc.repo.update.return_value = mgr
    assert m_svc.get_manager(3).id == 3
    assert m_svc.list_managers(PaginationParams()).total == 1
    assert m_svc.update_manager(3, LogisticManagerUpdate(first_name="New")).id == 3

    # Recipient
    r_svc = RecipientService(db)
    r_svc.repo = MagicMock()
    rec = MagicMock(
        id=4,
        first_name="R",
        last_name="L",
        phone="0600000000",
        email="r@example.com",
        address="Casa",
        parcels=[],
    )
    r_svc.repo.get_by_email.return_value = None
    r_svc.repo.create.return_value = rec
    assert (
        r_svc.create_recipient(
            RecipientCreate(
                first_name="R",
                last_name="L",
                phone="0600000000",
                email="r@example.com",
                address="Casa",
            )
        ).id
        == 4
    )
    r_svc.repo.get_by_id.return_value = rec
    r_svc.repo.list_paginated.return_value = ([rec], 1)
    r_svc.repo.update.return_value = rec
    assert r_svc.get_recipient(4).id == 4
    assert r_svc.list_recipients(PaginationParams()).total == 1
    assert r_svc.update_recipient(4, RecipientUpdate(address="Rabat")).id == 4
    r_svc.delete_recipient(4)

    # Tracking
    t_svc = TrackingService(db)
    t_svc.repo = MagicMock()
    t_svc.parcel_repo = MagicMock()
    t_svc.parcel_repo.get_by_id.return_value = MagicMock(id=1, client_id=1, courier_id=2)
    t_svc.repo.list_by_parcel.return_value = ([], 0)
    assert t_svc.get_parcel_history(1, PaginationParams(), current_user=mgr).total == 0
    with pytest.raises(ForbiddenError):
        t_svc.get_parcel_history(
            1, PaginationParams(), current_user=_user(99, UserRole.CLIENT_EXPEDITEUR)
        )

    # Zone
    z_svc = ZoneService(db)
    z_svc.repo = MagicMock()
    z_svc.repo.get_by_zip_code.return_value = None
    zone = Zone(id=1, name="Casa", zip_code="20000")
    z_svc.repo.create.return_value = zone
    z_svc.repo.get_by_id.return_value = zone
    z_svc.repo.list_paginated.return_value = ([zone], 1)
    z_svc.repo.update.return_value = zone
    assert z_svc.create_zone(ZoneCreate(name="Casa", zip_code="20000")).id == 1
    assert z_svc.get_zone(1).id == 1
    assert z_svc.list_zones(PaginationParams()).total == 1
    assert z_svc.update_zone(1, ZoneUpdate(name="Casa2")).id == 1
    z_svc.delete_zone(1)

    z_svc.repo.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        z_svc.get_zone(999)
