"""Custom application exceptions and handlers."""

from fastapi import FastAPI, Request , status
from fastapi.responses import JSONResponse

from app.core.logger import get_logger

logger = get_logger(__name__)

class AppException(Exception):

    status_code: int = status.HTTP_400_BAD_REQUEST
    error_code: str = "app_error"

    def __init__(self, message: str, *, error_code:str|None=None)-> None:
        self.message = message
        if error_code is not None:
            self.error_code = error_code
        super().__init__(message)

class NotFoundError(AppException):

    status_code = status.HTTP_404_NOT_FOUND
    error_code = "not_found"

class ConflictError(AppException):
    status_code = status.HTTP_409_CONFLICT
    error_code="conflict"

class BadRequestError(AppException):
    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "bad_request"

class InvalidStatusTransitionError(AppException):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    error_code = "invalid_status_transition"


class UnauthorizedError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "unauthorized"


class ForbiddenError(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "forbidden"


class ExternalServiceError(AppException):
    status_code = status.HTTP_502_BAD_GATEWAY
    error_code = "external_service_error"

def _error_payload(code:str, message:str) -> dict[str, dict[str,str]]:
    return {
        "error":{
            "code": code,
            "message": message,
        }
    }

async def app_exception_handler(_request: Request, exc: AppException) -> JSONResponse:

    logger.warning("domain_error code=%s status=%s message=%s",
                    exc.error_code,
                    exc.status_code, exc.message)
    return JSONResponse(
        status_code= exc.status_code,
        content=_error_payload(exc.error_code, exc.message),
    )

async def unhandled_exception_handler(_request: Request, exc: Exception)-> JSONResponse:

    logger.exception("unhandled_error: %s", exc)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=_error_payload("internal_server_error", "An unexpected error occurred."),
    )

def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)