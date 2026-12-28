"""FastAPI routes for the customer support chatbot."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.dependencies import DbSession
from app.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse
from app.modules.chatbot.service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


def get_chatbot_service(db: DbSession) -> ChatbotService:
    """Dependency provider for ChatbotService."""
    return ChatbotService(db)


ChatbotServiceDep = Annotated[ChatbotService, Depends(get_chatbot_service)]


@router.post("/ask", response_model=ChatbotResponse)
async def ask_chatbot(
    payload: ChatbotRequest,
    service: ChatbotServiceDep,
) -> ChatbotResponse:
    """Ask the YouExpress support chatbot a question."""
    return await service.ask(payload)
