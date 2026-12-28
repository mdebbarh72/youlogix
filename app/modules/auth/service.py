"""Authentication business logic."""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.logger import get_logger
from app.modules.auth.schemas import (
    AuthUserResponse,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
)
from app.shared.security import create_access_token, hash_password, verify_password
from app.shared.users.models import User, UserRole
from app.shared.users.repository import UserRepository

logger = get_logger(__name__)


class AuthService:
    """Service layer for user registration, login, and profile retrieval."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = UserRepository(db)

    def register(self, data: RegisterRequest) -> AuthUserResponse:
        """Register a new sender client account (CLIENT_EXPEDITEUR)."""
        if self.repo.get_by_email(data.email):
            raise ConflictError(f"User with email '{data.email}' already exists.")

        user = User(
            first_name=data.first_name,
            last_name=data.last_name,
            phone=data.phone,
            email=data.email,
            address=data.address,
            password=hash_password(data.password),
            role=UserRole.CLIENT_EXPEDITEUR,
            is_active=True,
        )
        created = self.repo.create(user)
        self.db.commit()
        logger.info(
            "user_registered user_id=%s email=%s role=%s",
            created.id,
            created.email,
            created.role,
        )
        return AuthUserResponse.model_validate(created)

    def login(self, data: LoginRequest) -> TokenResponse:
        """Authenticate a user by email and password and issue a JWT access token."""
        user = self.repo.get_by_email(data.email)
        if not user or not verify_password(data.password, user.password):
            raise UnauthorizedError("Invalid email or password.")
        if not user.is_active:
            raise UnauthorizedError("User account is inactive.")

        token = create_access_token(subject=user.id, role=user.role)
        logger.info("user_logged_in user_id=%s role=%s", user.id, user.role)
        return TokenResponse(access_token=token)

    def get_me(self, current_user: User) -> AuthUserResponse:
        """Return the authenticated user's profile."""
        return AuthUserResponse.model_validate(current_user)
