"""Pydantic schemas for authentication."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.shared.users.models import UserRole, VehicleType
from app.shared.users.schemas import EmailStrType, UserCreateBase


class RegisterRequest(UserCreateBase):
    """Schema for registering a sender client (CLIENT_EXPEDITEUR)."""

    address: str = Field(min_length=1, max_length=255)


class LoginRequest(BaseModel):
    """Schema for user login credentials."""

    email: EmailStrType
    password: str = Field(min_length=1, max_length=255)


class TokenResponse(BaseModel):
    """Schema for JWT access token responses."""

    access_token: str
    token_type: str = "bearer"


class AuthUserResponse(BaseModel):
    """Schema for the authenticated user profile."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime
    first_name: str
    last_name: str
    phone: str
    address: str | None = None
    vehicle: VehicleType | None = None
    zone_id: int | None = None
