"""Unit tests for password hashing (Argon2) and JWT token utilities."""

from datetime import timedelta

import jwt
import pytest

from app.core.config import settings
from app.core.exceptions import UnauthorizedError
from app.shared.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.shared.users.models import UserRole


def test_hash_and_verify_password() -> None:
    raw = "S3cur3P@ssword!"
    hashed = hash_password(raw)

    assert hashed != raw
    assert hashed.startswith("$argon2")
    assert verify_password(raw, hashed) is True
    assert verify_password("wrong-password", hashed) is False
    assert verify_password(raw, "not-a-valid-argon2-hash") is False


def test_create_and_decode_valid_jwt() -> None:
    token = create_access_token(subject=42, role=UserRole.GESTIONNAIRE)
    payload = decode_access_token(token)

    assert payload["sub"] == "42"
    assert payload["role"] == "GESTIONNAIRE"
    assert "exp" in payload


def test_decode_expired_jwt_raises_unauthorized() -> None:
    token = create_access_token(
        subject=7,
        role=UserRole.LIVREUR,
        expires_delta=timedelta(seconds=-10),
    )
    with pytest.raises(UnauthorizedError, match="expired"):
        decode_access_token(token)


def test_decode_tampered_jwt_raises_unauthorized() -> None:
    token = create_access_token(subject=1, role=UserRole.CLIENT_EXPEDITEUR)
    tampered = token[:-4] + "xxxx"
    with pytest.raises(UnauthorizedError):
        decode_access_token(tampered)


def test_decode_jwt_wrong_secret_raises_unauthorized() -> None:
    forged = jwt.encode(
        {"sub": "1", "role": "GESTIONNAIRE", "exp": 9999999999},
        "wrong-secret-key-1234567890",
        algorithm=settings.JWT_ALGORITHM,
    )
    with pytest.raises(UnauthorizedError):
        decode_access_token(forged)
