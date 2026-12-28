"""Seed an initial LogisticManager (User with role GESTIONNAIRE) directly into the database."""

import os

from app.core.database import SessionLocal
from app.modules.logistic_managers.repository import LogisticManagerRepository
from app.shared.security import hash_password
from app.shared.users.models import User, UserRole


def seed_manager(
    *,
    first_name: str,
    last_name: str,
    phone: str,
    email: str,
    password: str,
) -> None:
    """Insert a GESTIONNAIRE user if the email does not already exist."""
    db = SessionLocal()
    try:
        repo = LogisticManagerRepository(db)
        if repo.get_by_email(email):
            print(f"Manager '{email}' already exists. Skipping.")
            return

        manager = User(
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            email=email,
            password=hash_password(password),
            role=UserRole.GESTIONNAIRE,
            is_active=True,
        )
        repo.create(manager)
        db.commit()
        print(f"Created manager '{email}' (id={manager.id}).")
    finally:
        db.close()


if __name__ == "__main__":
    seed_manager(
        first_name=os.getenv("ADMIN_FIRST_NAME", "Admin"),
        last_name=os.getenv("ADMIN_LAST_NAME", "YouExpress"),
        phone=os.getenv("ADMIN_PHONE", "0600000000"),
        email=os.getenv("ADMIN_EMAIL", "admin@youexpress.ma"),
        password=os.getenv("ADMIN_PASSWORD", "ChangeMe123!"),
    )
