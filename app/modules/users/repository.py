""" sqlalchemy repository for logistic manager"""

from collections.abc import Sequence
from typing import Any

from sqlalchemy  import or_, select
from sqlalchemy.orm import Session

from app.modules.users.models import LogisticManager
from app.shared.pagination import PaginationParams, paginate_query

class LogisticManagerRepository:

    ALLOWED_SORT_FIELDS = {'id', "last_name", "first_name", "email"}

    def __init__(self, db:Session) -> None:
        self.db = db 

    def create(self, manager: LogisticManager)-> LogisticManager:

        self.db.add(manager)
        self.db.flush()
        self.db.refresh(manager)

        return manager

    def get_by_id(self, manager_id: int) -> LogisticManager | None:

        stmt = select(LogisticManager).where(LogisticManager.id == manager_id)
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> LogisticManager | None:

        stmt = select(LogisticManager).where(LogisticManager.id == id)
        return self.db.scalar(stmt)

    def list_paginated(
        self, 
        pagination: PaginationParams,
        search: str | None = None
    ) -> tuple[Sequence[LogisticManager], int]:
        stmt = select(LogisticManager)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    LogisticManager.first_name.ilike(pattern),
                    LogisticManager.last_name.ilike(pattern),
                    LogisticManager.email.ilike(pattern)
                )
            )
        return paginate_query(
            db = self.db,
            model = LogisticManager,
            stmt = stmt,
            pagination=pagination,
            allowed_sort_fields=self.ALLOWED_SORT_FIELDS
        )

    def update(self, manager: LogisticManager, **fields: Any) -> LogisticManager:

        for key, value in fields.items():
            setattr(manager, key, value)

        self.db.flush()
        self.db.refresh(manager)
        return manager

    def delete(self, manager: LogisticManager) -> None:
        self.db.delete(manager)
        self.db.flush()
    
