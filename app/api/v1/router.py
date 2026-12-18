"""API v1 root router."""

from fastapi import APIRouter

from app.modules.users.router import router as users_router
from app.modules.zones.router import router as zones_router

api_v1_router = APIRouter()
api_v1_router.include_router(zones_router)
api_v1_router.include_router(users_router)

