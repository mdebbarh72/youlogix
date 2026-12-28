"""API v1 root router."""

from fastapi import APIRouter

from app.modules.auth.router import router as auth_router
from app.modules.chatbot.router import router as chatbot_router
from app.modules.clients.router import router as clients_router
from app.modules.couriers.router import router as couriers_router
from app.modules.logistic_managers.router import router as logistic_managers_router
from app.modules.parcels.router import public_router as public_parcels_router
from app.modules.parcels.router import router as parcels_router
from app.modules.recipients.router import router as recipients_router
from app.modules.tracking.router import router as tracking_router
from app.modules.zones.router import router as zones_router

api_v1_router = APIRouter()
api_v1_router.include_router(auth_router)
api_v1_router.include_router(public_parcels_router)
api_v1_router.include_router(zones_router)
api_v1_router.include_router(logistic_managers_router)
api_v1_router.include_router(clients_router)
api_v1_router.include_router(recipients_router)
api_v1_router.include_router(couriers_router)
api_v1_router.include_router(parcels_router)
api_v1_router.include_router(tracking_router)
api_v1_router.include_router(chatbot_router)
