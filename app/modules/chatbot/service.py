"""Customer support chatbot service using an external vLLM / OpenAI-compatible REST API."""

import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import ExternalServiceError, NotFoundError
from app.core.logger import get_logger
from app.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse
from app.modules.parcels.repository import ParcelRepository

logger = get_logger(__name__)

SYSTEM_PROMPT = (
    "You are the YouExpress customer support assistant in Morocco. "
    "Answer clearly and concisely about parcel delivery, status meanings "
    "(created, collected, in_stock, in_transit, delivered), and shipping steps."
)


def _resolve_chat_completions_url(raw_url: str) -> str:
    """Normalize base vLLM URLs so both `/v1` and `/v1/chat/completions` work."""
    cleaned = raw_url.rstrip("/")
    if cleaned.endswith("/v1"):
        return f"{cleaned}/chat/completions"
    return cleaned


class ChatbotService:
    """Service layer for the YouExpress support chatbot."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.parcel_repo = ParcelRepository(db)

    async def ask(self, request: ChatbotRequest) -> ChatbotResponse:
        """Send a user question (with optional parcel context) to the vLLM REST API."""
        system_content = SYSTEM_PROMPT
        if request.parcel_id is not None:
            parcel = self.parcel_repo.get_by_id(request.parcel_id)
            if not parcel:
                raise NotFoundError(f"Parcel {request.parcel_id} not found.")
            system_content += (
                f"\n\nParcel context -> ID: {parcel.id}, status: {parcel.status.value}, "
                f"destination city: {parcel.city}, weight: {parcel.weight} kg, "
                f"description: {parcel.description}."
            )

        messages = [{"role": "system", "content": system_content}]
        messages.extend(
            {"role": msg.role, "content": msg.content} for msg in request.history
        )
        messages.append({"role": "user", "content": request.message})

        headers = {"Content-Type": "application/json"}
        if settings.LLM_API_KEY:
            headers["Authorization"] = f"Bearer {settings.LLM_API_KEY}"

        payload = {
            "model": settings.LLM_MODEL,
            "messages": messages,
            "temperature": settings.LLM_TEMPERATURE,
            "max_tokens": settings.LLM_MAX_TOKENS,
        }
        endpoint = _resolve_chat_completions_url(settings.LLM_API_URL)

        try:
            async with httpx.AsyncClient(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
                response = await client.post(endpoint, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
                reply = data["choices"][0]["message"]["content"].strip()
        except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
            logger.error("chatbot_llm_error endpoint=%s error=%s", endpoint, exc)
            raise ExternalServiceError(
                "Support chatbot service is currently unavailable."
            ) from exc

        logger.info(
            "chatbot_replied parcel_id=%s model=%s",
            request.parcel_id,
            settings.LLM_MODEL,
        )
        return ChatbotResponse(reply=reply, parcel_id=request.parcel_id)
