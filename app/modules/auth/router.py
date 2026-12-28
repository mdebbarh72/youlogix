"""FastAPI routes for authentication."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.dependencies import CurrentUser, DbSession
from app.modules.auth.schemas import (
    AuthUserResponse,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
)
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_auth_service(db: DbSession) -> AuthService:
    """Dependency provider for AuthService."""
    return AuthService(db)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


@router.post("/register", response_model=AuthUserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, service: AuthServiceDep) -> AuthUserResponse:
    """Register a new sender client (CLIENT_EXPEDITEUR)."""
    return service.register(payload)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, service: AuthServiceDep) -> TokenResponse:
    """Authenticate with email and password and obtain a JWT access token."""
    return service.login(payload)


@router.get("/me", response_model=AuthUserResponse)
def get_me(current_user: CurrentUser, service: AuthServiceDep) -> AuthUserResponse:
    """Return the currently authenticated user's profile."""
    return service.get_me(current_user)
