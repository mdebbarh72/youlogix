from collections.abc import Sequence

from app.modules.users.models import LogisticManager
from app.modules.users.schemas import LogisticManagerCreate, LogisticManagerResponse, LogisticManagerUpdate
from app .shared.pagination import PaginatedResponse

def to_logistic_manager_response(manager: LogisticManager) -> LogisticManagerResponse:
    return LogisticManagerResponse(
        id = manager.id, 
        user_type  = manager.user_type,
        last_name = manager.last_name,
        first_name= manager.first_name,
        phone = manager.phone,
        email = manager.email,
    )

def to_logistic_manager_list_response(
    managers: Sequence[LogisticManager],
    total: int, 
    page: int, 
    page_size: int
) -> PaginatedResponse[LogisticManagerResponse]:

    return PaginatedResponse.create(
        items = [to_logistic_manager_response(manager) for manager in managers],
        total = total, 
        page = page, 
        page_size = page_size
    )

def to_logistic_manager_model(
    data : LogisticManagerCreate,
    password_hash: str
) -> LogisticManager:
    return LogisticManager(
        last_name = data.last_name,
        first_name=  data.first_name,
        phone = data.phone,
        email = data.email,
        password = password_hash
    )