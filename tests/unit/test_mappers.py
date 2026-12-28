"""Unit tests for ORM-to-Pydantic mappers across all modules."""

from datetime import UTC, datetime

from app.modules.clients.mapper import to_client_list_response, to_client_model, to_client_response
from app.modules.clients.schemas import ClientCreate
from app.modules.couriers.mapper import (
    to_courier_list_response,
    to_courier_model,
    to_courier_response,
)
from app.modules.couriers.schemas import CourierCreate
from app.modules.logistic_managers.mapper import (
    to_logistic_manager_list_response,
    to_logistic_manager_response,
)
from app.modules.parcels.mapper import to_parcel_list_response, to_parcel_model, to_parcel_response
from app.modules.parcels.models import Parcel, Status
from app.modules.parcels.schemas import ParcelCreate
from app.modules.recipients.mapper import (
    to_recipient_list_response,
    to_recipient_model,
    to_recipient_response,
)
from app.modules.recipients.models import Recipient
from app.modules.recipients.schemas import RecipientCreate
from app.modules.tracking.mapper import (
    to_status_history_list_response,
    to_status_history_model,
    to_status_history_response,
)
from app.modules.tracking.models import StatusHistory
from app.modules.tracking.schemas import StatusHistoryCreate
from app.modules.zones.mapper import to_zone_list_response, to_zone_model, to_zone_response
from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate
from app.shared.users.models import User, UserRole, VehicleType


def test_client_mappers() -> None:
    payload = ClientCreate(
        first_name="Amina",
        last_name="Idrissi",
        phone="0611111111",
        email="amina@example.com",
        address="Rabat",
        password="Password123!",
    )
    model = to_client_model(payload)
    assert model.role == UserRole.CLIENT_EXPEDITEUR
    assert model.password != "Password123!"

    model.id = 1
    model.created_at = datetime.now(UTC)
    res = to_client_response(model)
    assert res.id == 1
    assert res.email == "amina@example.com"
    paginated = to_client_list_response([model], total=1, page=1, page_size=10)
    assert paginated.total == 1


def test_courier_and_manager_mappers() -> None:
    payload = CourierCreate(
        first_name="Karim",
        last_name="Tazi",
        phone="0622222222",
        email="karim@example.com",
        vehicle=VehicleType.bike,
        zone_id=2,
        password="Password123!",
    )
    courier = to_courier_model(payload)
    assert courier.role == UserRole.LIVREUR
    courier.id = 2
    courier.created_at = datetime.now(UTC)
    assert to_courier_response(courier).vehicle == VehicleType.bike
    assert to_courier_list_response([courier], total=1, page=1, page_size=10).total == 1

    manager = User(
        id=3,
        first_name="Nadia",
        last_name="Alami",
        phone="0633333333",
        email="nadia@example.com",
        password="hash",
        role=UserRole.GESTIONNAIRE,
        is_active=True,
        created_at=datetime.now(UTC),
    )
    assert to_logistic_manager_response(manager).role == UserRole.GESTIONNAIRE
    assert to_logistic_manager_list_response([manager], total=1, page=1, page_size=10).total == 1


def test_parcel_recipient_zone_tracking_mappers() -> None:
    p_model = to_parcel_model(
        ParcelCreate(
            description="Docs",
            weight=0.5,
            city="Fes",
            client_id=1,
            recipient_id=1,
            zone_id=1,
        )
    )
    p_model.id = 10
    assert to_parcel_response(p_model).status == Status.created
    assert to_parcel_list_response([p_model], total=1, page=1, page_size=10).total == 1

    r_model: Recipient = to_recipient_model(
        RecipientCreate(
            first_name="Omar",
            last_name="Fassi",
            phone="0644444444",
            email="omar@example.com",
            address="Fes",
        )
    )
    r_model.id = 5
    assert to_recipient_response(r_model).email == "omar@example.com"
    assert to_recipient_list_response([r_model], total=1, page=1, page_size=10).total == 1

    z_model: Zone = to_zone_model(ZoneCreate(name="Centre", zip_code="20000"))
    z_model.id = 1
    assert to_zone_response(z_model).name == "Centre"
    assert to_zone_list_response([z_model], total=1, page=1, page_size=10).total == 1

    h_model: StatusHistory = to_status_history_model(
        StatusHistoryCreate(parcel_id=10, old_status=Status.created, new_status=Status.collected)
    )
    h_model.id = 1
    h_model.created_at = datetime.now(UTC)
    assert to_status_history_response(h_model).new_status == Status.collected
    assert to_status_history_list_response([h_model], total=1, page=1, page_size=10).total == 1
