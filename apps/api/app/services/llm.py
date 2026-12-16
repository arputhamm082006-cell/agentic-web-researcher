"""Generic LLM provider client.

Supports OpenAI-compatible chat completion APIs (OpenAI, OpenRouter, Groq,
Together, DeepSeek, Mistral, Ollama, Gemini OpenAI endpoint, and others)
plus the Anthropic Messages API.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import httpx

from app.core.config import get_settings
from app.core.errors import AppError, ErrorCode

DEFAULT_BASES = {
    "openai": "https://api.openai.com/v1",
    "anthropic": "https://api.anthropic.com/v1",
}


@dataclass
class ProviderConfig:
    """Resolved provider settings for one chat request."""

    provider: str
    api_base: str
    api_key: str
    model: str
    headers: dict[str, str] = field(default_factory=dict)
    max_tokens: int = 1024
    temperature: float = 0.7


def resolve_config(
    *,
    provider: str | None = None,
    api_base: str | None = None,
    api_key: str | None = None,
    model: str | None = None,
    headers: dict[str, str] | None = None,
    max_tokens: int | None = None,
    temperature: float | None = None,
) -> ProviderConfig:
    """Merge request overrides with server settings."""
    settings = get_settings()

    chosen_provider = (provider or settings.LLM_PROVIDER or "openai").strip().lower()
    if chosen_provider not in DEFAULT_BASES:
        raise AppError(
            f"Unsupported provider '{chosen_provider}'. Use 'openai' (OpenAI-compatible) or 'anthropic'.",
            status_code=400,
            error_code=ErrorCode.VALIDATION_ERROR,
        )

    resolved_base = (
        (api_base or settings.LLM_API_BASE or "").strip()
        or (
            settings.OPENAI_API_BASE
            if chosen_provider == "openai"
            else DEFAULT_BASES[chosen_provider]
        )
        or DEFAULT_BASES[chosen_provider]
    )
    resolved_key = (api_key or settings.LLM_API_KEY or "").strip()
    if not resolved_key and chosen_provider == "openai":
        resolved_key = (settings.OPENAI_API_KEY or "").strip()
    resolved_model = (
        (model or settings.LLM_MODEL or "").strip()
        or (settings.OPENAI_MODEL if chosen_provider == "openai" else "")
    )

    if not resolved_key:
        raise AppError(
            "No API key configured. Open API settings in the chat and add a key, or set LLM_API_KEY in the backend .env.",
            status_code=400,
            error_code=ErrorCode.CONFIGURATION_ERROR,
        )
    if not resolved_model:
        raise AppError(
            "No model configured. Set a model in API settings or set LLM_MODEL in the backend .env.",
            status_code=400,
            error_code=ErrorCode.CONFIGURATION_ERROR,
        )

    return ProviderConfig(
        provider=chosen_provider,
        api_base=resolved_base.rstrip("/"),
        api_key=resolved_key,
        model=resolved_model,
        headers=dict(headers or {}),
        max_tokens=max_tokens or 1024,
        temperature=0.7 if temperature is None else temperature,
    )


def _openai_url(base: str) -> str:
    if base.endswith("/chat/completions"):
        return base
    return f"{base}/chat/completions"


def _anthropic_url(base: str) -> str:
    if base.endswith("/messages"):
        return base
    if base.endswith("/v1"):
        return f"{base}/messages"
    return f"{base}/v1/messages"


def _extract_content(content: Any) -> str:
    """Extract text from a string or content-part list."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for part in content:
            if isinstance(part, dict):
                text = part.get("text") or part.get("content")
                if isinstance(text, str):
                    parts.append(text)
            elif isinstance(part, str):
                parts.append(part)
        return "".join(parts)
    return ""


async def chat_completion(
    messages: list[dict[str, str]],
    config: ProviderConfig,
    *,
    timeout: float = 60.0,
) -> str:
    """Send chat messages to the configured provider and return the reply text."""
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            if config.provider == "anthropic":
                system_parts = [m["content"] for m in messages if m["role"] == "system"]
                chat_messages = [m for m in messages if m["role"] != "system"]
                headers = {
                    "content-type": "application/json",
                    "anthropic-version": "2023-06-01",
                    **config.headers,
                }
                if config.api_key:
                    headers["x-api-key"] = config.api_key
                payload: dict[str, Any] = {
                    "model": config.model,
                    "max_tokens": config.max_tokens,
                    "temperature": config.temperature,
                    "messages": chat_messages,
                }
                if system_parts:
                    payload["system"] = "\n\n".join(system_parts)
                response = await client.post(
                    _anthropic_url(config.api_base),
                    headers=headers,
                    json=payload,
                )
            else:
                headers = {
                    "content-type": "application/json",
                    **config.headers,
                }
                if config.api_key:
                    headers["authorization"] = f"Bearer {config.api_key}"
                payload = {
                    "model": config.model,
                    "messages": messages,
                    "temperature": config.temperature,
                    "max_tokens": config.max_tokens,
                }
                response = await client.post(
                    _openai_url(config.api_base),
                    headers=headers,
                    json=payload,
                )
    except httpx.TimeoutException as exc:
        raise AppError(
            "The LLM API request timed out.",
            status_code=504,
            error_code=ErrorCode.SERVICE_TIMEOUT,
        ) from exc
    except httpx.HTTPError as exc:
        raise AppError(
            f"Could not reach the LLM API: {exc}",
            status_code=502,
            error_code=ErrorCode.EXTERNAL_SERVICE_ERROR,
        ) from exc

    if response.status_code >= 400:
        detail = response.text[:500]
        raise AppError(
            f"LLM API returned {response.status_code}: {detail}",
            status_code=502,
            error_code=ErrorCode.EXTERNAL_SERVICE_ERROR,
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise AppError(
            "LLM API returned invalid JSON.",
            status_code=502,
            error_code=ErrorCode.LLM_RESPONSE_PARSE_ERROR,
        ) from exc

    if config.provider == "anthropic":
        content = data.get("content")
        reply = _extract_content(content)
    else:
        choices = data.get("choices") or []
        if not choices:
            raise AppError(
                "LLM API response had no choices.",
                status_code=502,
                error_code=ErrorCode.LLM_RESPONSE_PARSE_ERROR,
            )
        message = choices[0].get("message") or {}
        reply = _extract_content(message.get("content"))

    if not reply.strip():
        raise AppError(
            "LLM API returned an empty reply.",
            status_code=502,
            error_code=ErrorCode.LLM_RESPONSE_PARSE_ERROR,
        )
    return reply.strip()
