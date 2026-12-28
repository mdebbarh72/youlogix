"""Unit tests for AuthService with mocked UserRepository."""

from datetime import UTC, datetime
from unittest.mock import MagicMock

import pytest

from app.core.exceptions import ConflictError, UnauthorizedError
from app.modules.auth.schemas import LoginRequest, RegisterRequest
from app.modules.auth.service import AuthService
from app.shared.security import decode_access_token, hash_password
from app.shared.users.models import User, UserRole


def _make_user(
    *,
    user_id: int = 1,
    email: str = "client@example.com",
    password: str = "Secret123!",
    role: UserRole = UserRole.CLIENT_EXPEDITEUR,
    is_active: bool = True,
) -> User:
    return User(
        id=user_id,
        email=email,
        password=hash_password(password),
        role=role,
        is_active=is_active,
        created_at=datetime.now(UTC),
        first_name="Sara",
        last_name="Bennani",
        phone="0612345678",
        address="Casablanca",
    )


def test_register_creates_client_user() -> None:
    db = MagicMock()
    service = AuthService(db)
    service.repo = MagicMock()
    service.repo.get_by_email.return_value = None
    service.repo.create.side_effect = lambda u: setattr(u, "id", 10) or setattr(
        u, "created_at", datetime.now(UTC)
    ) or u

    payload = RegisterRequest(
        first_name="Sara",
        last_name="Bennani",
        phone="0612345678",
        email="sara@example.com",
        address="Casablanca",
        password="Password123!",
    )
    result = service.register(payload)

    assert result.id == 10
    assert result.role == UserRole.CLIENT_EXPEDITEUR
    assert result.email == "sara@example.com"
    created_arg = service.repo.create.call_args[0][0]
    assert created_arg.password != "Password123!"
    db.commit.assert_called_once()


def test_register_duplicate_email_raises_conflict() -> None:
    db = MagicMock()
    service = AuthService(db)
    service.repo = MagicMock()
    service.repo.get_by_email.return_value = _make_user()

    payload = RegisterRequest(
        first_name="Sara",
        last_name="Bennani",
        phone="0612345678",
        email="client@example.com",
        address="Casablanca",
        password="Password123!",
    )
    with pytest.raises(ConflictError):
        service.register(payload)


def test_login_valid_credentials_returns_token() -> None:
    db = MagicMock()
    service = AuthService(db)
    service.repo = MagicMock()
    service.repo.get_by_email.return_value = _make_user(user_id=5, role=UserRole.GESTIONNAIRE)

    token_res = service.login(LoginRequest(email="client@example.com", password="Secret123!"))
    assert token_res.token_type == "bearer"
    claims = decode_access_token(token_res.access_token)
    assert claims["sub"] == "5"
    assert claims["role"] == "GESTIONNAIRE"


def test_login_invalid_password_raises_unauthorized() -> None:
    db = MagicMock()
    service = AuthService(db)
    service.repo = MagicMock()
    service.repo.get_by_email.return_value = _make_user()

    with pytest.raises(UnauthorizedError):
        service.login(LoginRequest(email="client@example.com", password="WrongPassword"))


def test_login_inactive_user_raises_unauthorized() -> None:
    db = MagicMock()
    service = AuthService(db)
    service.repo = MagicMock()
    service.repo.get_by_email.return_value = _make_user(is_active=False)

    with pytest.raises(UnauthorizedError):
        service.login(LoginRequest(email="client@example.com", password="Secret123!"))


def test_get_me_returns_profile() -> None:
    service = AuthService(MagicMock())
    user = _make_user(user_id=3)
    res = service.get_me(user)
    assert res.id == 3
    assert res.email == "client@example.com"
