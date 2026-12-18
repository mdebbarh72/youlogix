"""Pydantic schemas for the customer support chatbot."""

from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Single message in a chatbot conversation."""

    role: Literal["user", "assistant"]
    content: str = Field(min_length=1)


class ChatbotRequest(BaseModel):
    """Schema for sending a message to the support chatbot."""

    message: str = Field(min_length=1, max_length=2000)
    parcel_id: int | None = Field(default=None, gt=0)
    history: list[ChatMessage] = Field(default_factory=list)


class ChatbotResponse(BaseModel):
    """Schema for the support chatbot response."""

    reply: str
    parcel_id: int | None = None
