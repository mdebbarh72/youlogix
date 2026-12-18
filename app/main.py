"""FastAPI application entry point."""

# TODO: Initialize FastAPI app, middleware, exception handlers, and routers.
from fastapi import FastAPI

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logger import setup_logging

from app.api.v1.router import api_v1_router

setup_logging()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION
)

app.include_router(api_v1_router, prefix = settings.API_V1_PREFIX)
register_exception_handlers(app)

@app.get('/health', tags=["Health"])
def health_check()-> dict[str, str]:
    return {
        "status" : "ok"
    }