"""Chat endpoint backed by any configured LLM API."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.services.llm import chat_completion, resolve_config

router = APIRouter()


class ChatMessage(BaseModel):
    """One chat message."""

    role: Literal["system", "user", "assistant"]
    content: str = Field(..., min_length=1, max_length=20000)


class ProviderRequest(BaseModel):
    """Optional per-request provider settings from the UI."""

    provider: str | None = None
    api_base: str | None = None
    api_key: str | None = None
    model: str | None = None
    headers: dict[str, str] | None = None


class ChatRequest(BaseModel):
    """Chat request payload."""

    messages: list[ChatMessage] = Field(..., min_length=1)
    provider: ProviderRequest | None = None
    max_tokens: int | None = Field(None, ge=1, le=32000)
    temperature: float | None = Field(None, ge=0.0, le=2.0)


class ChatResponse(BaseModel):
    """Chat response payload."""

    reply: str
    provider: str
    model: str


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Send a chat conversation to the configured LLM provider."""
    settings = get_settings()
    override = request.provider

    config = resolve_config(
        provider=override.provider if override else None,
        api_base=override.api_base if override else None,
        api_key=override.api_key if override else None,
        model=override.model if override else None,
        headers=override.headers if override else None,
        max_tokens=request.max_tokens,
        temperature=request.temperature,
    )

    messages = [message.model_dump() for message in request.messages]
    if not any(message["role"] == "system" for message in messages):
        messages.insert(0, {"role": "system", "content": settings.LLM_SYSTEM_PROMPT})

    reply = await chat_completion(messages, config)
    return ChatResponse(reply=reply, provider=config.provider, model=config.model)
