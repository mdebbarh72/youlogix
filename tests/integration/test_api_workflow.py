"""Integration tests covering auth, RBAC, data isolation, parcel lifecycle, filters, and public endpoint."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.shared.security import hash_password
from app.shared.users.models import User, UserRole


def _seed_manager(db: Session, email: str = "manager@youexpress.ma") -> User:
    manager = User(
        first_name="Admin",
        last_name="Manager",
        phone="0600000001",
        email=email,
        password=hash_password("ManagerPass123!"),
        role=UserRole.GESTIONNAIRE,
        is_active=True,
    )
    db.add(manager)
    db.commit()
    db.refresh(manager)
    return manager


def _login(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_auth_flow_and_401_403(client: TestClient, db_session: Session) -> None:
    # Unauthenticated access -> 401
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/parcels").status_code == 401
    assert client.get("/api/v1/parcels", headers=_auth_header("invalid.jwt.token")).status_code == 401

    # Register client -> 201
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "first_name": "Sara",
            "last_name": "Bennani",
            "phone": "0612345678",
            "email": "sara@example.com",
            "address": "Casablanca",
            "password": "Password123!",
        },
    )
    assert reg_res.status_code == 201, reg_res.text
    assert reg_res.json()["role"] == "CLIENT_EXPEDITEUR"

    # Login -> 200 + /auth/me -> 200
    client_token = _login(client, "sara@example.com", "Password123!")
    me_res = client.get("/api/v1/auth/me", headers=_auth_header(client_token))
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "sara@example.com"

    # Client cannot access manager-only endpoints -> 403
    zone_forbidden = client.post(
        "/api/v1/zone",
        json={"name": "Casa", "zip_code": "20000"},
        headers=_auth_header(client_token),
    )
    assert zone_forbidden.status_code == 403
    assert client.get("/api/v1/logistic-managers", headers=_auth_header(client_token)).status_code == 403


def test_full_parcel_lifecycle_isolation_pagination_and_public(
    client: TestClient,
    db_session: Session,
) -> None:
    _seed_manager(db_session)
    mgr_token = _login(client, "manager@youexpress.ma", "ManagerPass123!")

    # 1. Manager creates zone and two couriers
    zone_res = client.post(
        "/api/v1/zone",
        json={"name": "Casablanca Centre", "zip_code": "20000"},
        headers=_auth_header(mgr_token),
    )
    assert zone_res.status_code == 201
    zone_id = zone_res.json()["id"]

    courier1_res = client.post(
        "/api/v1/couriers",
        json={
            "first_name": "Karim",
            "last_name": "Tazi",
            "phone": "0622222221",
            "email": "courier1@youexpress.ma",
            "vehicle": "bike",
            "zone_id": zone_id,
            "password": "CourierPass123!",
        },
        headers=_auth_header(mgr_token),
    )
    assert courier1_res.status_code == 201, courier1_res.text
    courier1_id = courier1_res.json()["id"]

    courier2_res = client.post(
        "/api/v1/couriers",
        json={
            "first_name": "Youssef",
            "last_name": "Alaoui",
            "phone": "0622222222",
            "email": "courier2@youexpress.ma",
            "vehicle": "car",
            "zone_id": zone_id,
            "password": "CourierPass123!",
        },
        headers=_auth_header(mgr_token),
    )
    assert courier2_res.status_code == 201

    # 2. Register two clients
    c1 = client.post(
        "/api/v1/auth/register",
        json={
            "first_name": "Client",
            "last_name": "One",
            "phone": "0611111111",
            "email": "c1@example.com",
            "address": "Casa",
            "password": "Password123!",
        },
    ).json()
    client.post(
        "/api/v1/auth/register",
        json={
            "first_name": "Client",
            "last_name": "Two",
            "phone": "0611111112",
            "email": "c2@example.com",
            "address": "Rabat",
            "password": "Password123!",
        },
    )
    c1_token = _login(client, "c1@example.com", "Password123!")
    c2_token = _login(client, "c2@example.com", "Password123!")
    courier1_token = _login(client, "courier1@youexpress.ma", "CourierPass123!")
    courier2_token = _login(client, "courier2@youexpress.ma", "CourierPass123!")

    # 3. Client 1 creates a recipient and two parcels
    rec_res = client.post(
        "/api/v1/recipients",
        json={
            "first_name": "Omar",
            "last_name": "Fassi",
            "phone": "0633333333",
            "email": "omar@example.com",
            "address": "Marrakech",
        },
        headers=_auth_header(c1_token),
    )
    assert rec_res.status_code == 201
    rec_id = rec_res.json()["id"]

    p1_res = client.post(
        "/api/v1/parcels",
        json={
            "description": "Laptop",
            "weight": 2.0,
            "city": "Marrakech",
            "client_id": c1["id"],
            "recipient_id": rec_id,
            "zone_id": zone_id,
        },
        headers=_auth_header(c1_token),
    )
    assert p1_res.status_code == 201
    p1_id = p1_res.json()["id"]

    client.post(
        "/api/v1/parcels",
        json={
            "description": "Phone",
            "weight": 0.5,
            "city": "Agadir",
            "client_id": c1["id"],
            "recipient_id": rec_id,
            "zone_id": zone_id,
        },
        headers=_auth_header(c1_token),
    )

    # 4. Data isolation: Client 2 cannot read Client 1's parcel -> 403, list -> empty
    assert client.get(f"/api/v1/parcels/{p1_id}", headers=_auth_header(c2_token)).status_code == 403
    assert client.get("/api/v1/parcels", headers=_auth_header(c2_token)).json()["total"] == 0

    # 5. Manager assigns courier1 to parcel 1
    assign_res = client.patch(
        f"/api/v1/parcels/{p1_id}/assign",
        json={"courier_id": courier1_id},
        headers=_auth_header(mgr_token),
    )
    assert assign_res.status_code == 200
    assert assign_res.json()["courier_id"] == courier1_id

    # Courier 2 cannot update or view parcel 1 -> 403
    assert (
        client.patch(
            f"/api/v1/parcels/{p1_id}/status",
            json={"status": "collected"},
            headers=_auth_header(courier2_token),
        ).status_code
        == 403
    )

    # 6. Courier 1 transitions parcel 1 through full lifecycle
    for next_status in ["collected", "in_stock", "in_transit", "delivered"]:
        st_res = client.patch(
            f"/api/v1/parcels/{p1_id}/status",
            json={"status": next_status},
            headers=_auth_header(courier1_token),
        )
        assert st_res.status_code == 200
        assert st_res.json()["status"] == next_status

    # Tracking history has 5 entries (created + 4 transitions)
    hist_res = client.get(
        f"/api/v1/tracking/parcels/{p1_id}",
        headers=_auth_header(c1_token),
    )
    assert hist_res.status_code == 200
    assert hist_res.json()["total"] == 5

    # 7. Pagination & filters
    filtered = client.get(
        "/api/v1/parcels?status=delivered&city=Marrakech&page=1&page_size=1",
        headers=_auth_header(mgr_token),
    )
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert filtered.json()["items"][0]["id"] == p1_id

    # 8. Public endpoint (no auth) returns only status, last_updated, city
    pub_res = client.get(f"/api/v1/public/colis/{p1_id}/statut")
    assert pub_res.status_code == 200
    pub_data = pub_res.json()
    assert set(pub_data.keys()) == {"status", "last_updated", "city"}
    assert pub_data["status"] == "delivered"
    assert pub_data["city"] == "Marrakech"
    assert pub_data["last_updated"] is not None
