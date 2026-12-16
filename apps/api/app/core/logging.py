"""Structured logging configuration for the Agentic Web Researcher Platform.

Uses structlog for JSON-formatted logs with context, correlation IDs,
and redaction of sensitive values.
"""

from __future__ import annotations

import logging
import re
import sys
from contextvars import ContextVar
from functools import lru_cache
from typing import Any

try:
    import orjson
except Exception:
    orjson = None
from pydantic import Field


from app.core.config import get_settings

# Context variables for request correlation
request_id_ctx: ContextVar[str | None] = ContextVar("request_id", default=None)
user_id_ctx: ContextVar[str | None] = ContextVar("user_id", default=None)


class RedactingJSONFormatter(logging.Formatter):
    """JSON log formatter that redacts sensitive values."""

    SENSITIVE_PATTERNS = [
        (r"(?i)api[_-]?key\s*[=:]\s*[^\s,&]+", "[REDACTED_API_KEY]"),
        (r"(?i)secret[_-]?key\s*[=:]\s*[^\s,&]+", "[REDACTED_SECRET]"),
        (r"(?i)password\s*[=:]\s*[^\s,&]+", "[REDACTED_PASSWORD]"),
        (r"(?i)token\s*[=:]\s*[^\s,&]+", "[REDACTED_TOKEN]"),
        (r"eyJ[a-zA-Z0-9_-]+\.eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+", "[REDACTED_JWT]"),
    ]

    def format(self, record: logging.LogRecord) -> str:
        record.msg = self._redact(record.getMessage())
        record.args = self._redact_args(record.args)
        return super().format(record)

    def _redact(self, message: str) -> str:
        for pattern, replacement in self.SENSITIVE_PATTERNS:
            message = re.sub(pattern, replacement, message)
        return message

    def _redact_args(self, args: tuple[Any, ...] | None) -> tuple[Any, ...] | None:
        if args is None:
            return args
        return tuple(
            self._redact(str(arg)) if isinstance(arg, str) else arg for arg in args
        )


def _build_structlog_processors(
    use_json: bool, log_level: str
) -> list[logging.Handler | Any]:
    """Build structlog processor chain."""
    import structlog

    renderer = structlog.processors.JSONRenderer() if use_json else structlog.dev.ConsoleRenderer(colors=True)

    return [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.CallsiteParameterAdder(
            parameters=[
                structlog.processors.CallsiteParameter.MODULE,
                structlog.processors.CallsiteParameter.FUNCTION_NAME,
                structlog.processors.CallsiteParameter.LINE_NUMBER,
            ]
        ),
        renderer,
    ]


@lru_cache
def configure_logging() -> None:
    """Configure structured logging with structlog and standard logging."""
    settings = get_settings()
    use_json = settings.LOG_FORMAT == "json"
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    # Configure standard library logging root with redacting handler
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Clear existing handlers to avoid duplication
    root_logger.handlers = []

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(RedactingJSONFormatter("%(message)s"))
    root_logger.addHandler(handler)

    # Configure structlog
    import structlog

    structlog.configure(
        processors=_build_structlog_processors(use_json, settings.LOG_LEVEL),
        context_class=orjson.OrderedDict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # Attach standard library loggers to structlog
    structlog.stdlib.add_standard_library_logging(root_logger)

    # Detect and log first event with correlation IDs
    @structlog.stdlib.AsyncBoundLogger.push_processor
    def attach_context(logger: Any, method_name: str, event_dict: dict[str, Any]) -> dict[str, Any]:
        """Attach correlation context to every log event."""
        rid = request_id_ctx.get()
        uid = user_id_ctx.get()
        if rid:
            event_dict["request_id"] = rid
        if uid:
            event_dict["user_id"] = uid
        return event_dict

    logger = structlog.get_logger()
    logger.info(
        "Logging configured",
        log_level=settings.LOG_LEVEL,
        json_format=use_json,
    )


def get_logger(name: str | None = None) -> Any:
    """Get a structured logger instance."""
    import structlog

    return structlog.get_logger(name or __name__)


def bind_request_context(request_id_value: str, user_id_value: str | None = None) -> None:
    """Bind request and user context to the current logging context."""
    request_id_ctx.set(request_id_value)
    if user_id_value:
        user_id_ctx.set(user_id_value)


def clear_context() -> None:
    """Clear logging context variables."""
    request_id_ctx.set(None)
    user_id_ctx.set(None)
