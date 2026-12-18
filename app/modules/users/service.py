

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.logger import get_logger

from app.modules.users.mapper import (
    to_logistic_manager_response,
    to_logistic_manager_list_response,
    to_logistic_manager_model
)

from app.modules.users.repository import LogisticManagerRepository
from app.modules.users.schemas import (
    LogisticManagerCreate,
    LogisticManagerUpdate,
    LogisticManagerResponse
)

from app.shared.pagination import PaginatedResponse, PaginationParams

from argon2 import PasswordHasher, Type
from argon2.exceptions import VerificationError, InvalidHash


logger = get_logger(__name__)

password_hasher = PasswordHasher(
    time_cost=2,
    memory_cost=19456,
    parallelism=1,
    hash_len= 32,
    salt_len= 16,
    type= Type.ID
)

def _hash_password(password: str) -> str:
    return password_hasher.hash(password)


class LogisticManagerService:

    def __init__(self, db: Session) -> None:
        self.db = db,
        self.repo = LogisticManagerRepository(db)

    def create_manager(self, data: LogisticManagerCreate) -> LogisticManagerResponse:
        if self.repo.get_by_email(data.email):
            raise ConflictError(f"Logistic manager with email '{data.email}' already exists")

        manager = self.repo.create(
            to_logistic_manager_model(data,password_hash= _hash_password(data.password))
        )

        self.db.commit()

        logger.info("logistic_manager_created manager_id=%s email=%s", manager.id, manager.email)
        return to_logistic_manager_response(manager)

    def get_manager(self, manager_id: int) -> LogisticManagerResponse:
        manager = self.repo.get_by_id(manager_id)

        if not manager:
            raise NotFoundError(f"unable to find logistic manager with id : {manager_id}")

        return to_logistic_manager_response(manager)

    def list_managers(
        self,
        pagination : PaginationParams,
        search: str | None = None
    ) -> PaginatedResponse[LogisticManagerResponse]:

        managers, total = self.repo.list_paginated(pagination = pagination, search  = search)

        return to_logistic_manager_list_response(
            managers  = managers,
            total = total,
            page = pagination.page,
            page_size = pagination.page_size
        )

    def update_manager(
        self, 
        manager_id: int,
        data: LogisticManagerUpdate
    ) -> LogisticManagerResponse:
        manager = self.repo.get_by_id(manager_id)

        if not manager: 
            raise not NotFoundError(f"Logistic manager with id '{manager_id}' not found")

        updates = data.model_dump(exclude_unset = True)
        new_email = updates.get("email")

        if new_email and new_email != manager.email and self.repo.get_by_email(new_email):
            raise ConflictError(f"Logistic manager with email '{new_email}' already exists.")

        updated = self.repo.update(manager, **updates)
        self.db.commit()

        logger.info("logistic_manager_updated manager_id=%s", manager_id)
        return to_logistic_manager_response(updated)

    def delete_manager(self, manager_id: int) -> None :
        manager = self.repo.get_by_id(manager_id)
        if not manager:
            raise NotFoundError(f"Logistic manager {manager_id} not found")

        self.repo.delete(manager)
        self.db.commit()
        logger.info("logistic_manager_deleted manager_id=%s", manager_id)

    