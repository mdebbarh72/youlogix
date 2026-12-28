"""Shared SQLAlchemy repository for User entities."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.shared.users.models import User


class UserRepository:
    """Data access layer for unified User entities."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, user: User) -> User:
        """Persist a new User entity in the current transaction."""
        self.db.add(user)
        self.db.flush()
        self.db.refresh(user)
        return user

    def get_by_id(self, user_id: int) -> User | None:
        """Retrieve a User by primary key."""
        stmt = select(User).where(User.id == user_id)
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> User | None:
        """Retrieve a User by email address."""
        stmt = select(User).where(User.email == email)
        return self.db.scalar(stmt)
