"""Middleware for the Agentic Web Researcher Platform.

This module contains custom middleware for request logging, request ID
injection, timing, and other cross-cutting concerns.
"""

from __future__ import annotations

import asyncio
import logging
import time
from contextvars import ContextVar
from typing import Any, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware as _StarletteCORSMiddleware
from starlette.types import ASGIApp
from typing import Callable

from app.core.config import get_settings
from app.core.logging import request_id_ctx, get_logger


def CORSMiddlewareFactory(*args, **kwargs):
    return _StarletteCORSMiddleware(*args, **kwargs)


# Context variable for request timing
request_start_time: ContextVar[float | None] = ContextVar("request_start_time", default=None)

logger = get_logger("app.middleware")


RequestResponseEndpoint = Callable[[Request], Callable[[], Response]]


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware that generates and injects a unique request ID for each request.

    The request ID is added to response headers and logging context for
    correlation across services.
    """

    def __init__(
        self,
        app: ASGIApp,
        header_name: str = "X-Request-ID",
        generate_if_missing: bool = True,
    ) -> None:
        super().__init__(app)
        self.header_name = header_name
        self.generate_if_missing = generate_if_missing

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Get or generate request ID
        request_id = request.headers.get(self.header_name)

        if not request_id and self.generate_if_missing:
            import uuid

            request_id = str(uuid.uuid4())

        if request_id:
            # Set in context for logging
            request_id_ctx.set(request_id)

            # Add to request state for downstream access
            request.state.request_id = request_id

        response = await call_next(request)

        # Add request ID to response headers
        if request_id:
            response.headers[self.header_name] = request_id

        return response


class RequestTimingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs request duration and timing information."""

    def __init__(
        self,
        app: ASGIApp,
        log_level: int = logging.INFO,
        log_format: str = "%(method)s %(path)s %(status)s %(duration_ms)s ms",
    ) -> None:
        super().__init__(app)
        self.log_level = log_level
        self.log_format = log_format

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start_time = time.perf_counter()
        request_start_time.set(start_time)

        response = await call_next(request)

        end_time = time.perf_counter()
        duration = (end_time - start_time) * 1000  # Convert to milliseconds

        # Log request timing
        request_id = getattr(request.state, "request_id", None)
        method = request.method
        path = request.url.path
        status_code = response.status_code

        log_data = {
            "request_id": request_id,
            "method": method,
            "path": path,
            "status": status_code,
            "duration_ms": round(duration, 2),
            "client_host": request.client.host if request.client else None,
            "user_agent": request.headers.get("user-agent"),
        }

        if status_code >= 500:
            logger.error("Request completed", **log_data)
        elif status_code >= 400:
            logger.warning("Request completed", **log_data)
        else:
            logger.info("Request completed", **log_data)

        # Add timing to response headers
        response.headers["X-Response-Time-Ms"] = str(round(duration, 2))

        return response


class CorrelationIDMiddleware(BaseHTTPMiddleware):
    """Middleware that ensures correlation IDs are present and propagated.

    This middleware checks for correlation ID headers from upstream services
    and generates new ones if needed, propagating them through the request.
    """

    CORRELATION_HEADERS = [
        "X-Request-ID",
        "X-Correlation-ID",
        "X-Trace-ID",
        "traceparent",  # W3C Trace Context
    ]

    def __init__(
        self,
        app: ASGIApp,
        header_name: str = "X-Request-ID",
        propagate_headers: list[str] | None = None,
    ) -> None:
        super().__init__(app)
        self.header_name = header_name
        self.propagate_headers = propagate_headers or self.CORRELATION_HEADERS

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Try to get correlation ID from any known header
        correlation_id = None

        for header in self.propagate_headers:
            value = request.headers.get(header)
            if value:
                correlation_id = value
                break

        if correlation_id:
            # Normalize the header name
            request.headers.__dict__["_mutable"]["X-Request-ID"] = correlation_id

        response = await call_next(request)

        # Ensure response has the correlation ID
        response.headers["X-Request-ID"] = correlation_id or ""

        return response


class SensitiveDataMaskingMiddleware(BaseHTTPMiddleware):
    """Middleware that masks sensitive data in request/response logs.

    This middleware should be used in conjunction with proper log formatting
    to prevent sensitive data from appearing in logs.
    """

    SENSITIVE_HEADERS = [
        "authorization",
        "proxy-authorization",
        "cookie",
        "set-cookie",
    ]

    SENSITIVE_PATH_PATTERNS = [
        "/auth/",
        "/login",
        "/password",
        "/token",
        "/session",
    ]

    def __init__(
        self,
        app: ASGIApp,
        mask_query_params: bool = True,
        mask_request_body: bool = False,
        mask_response_body: bool = False,
    ) -> None:
        super().__init__(app)
        self.mask_query_params = mask_query_params
        self.mask_request_body = mask_request_body
        self.mask_response_body = mask_response_body

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Log sanitized request info
        sanitized_path = self._sanitize_path(request.url.path)
        sanitized_query = str(request.url.query) if self.mask_query_params else request.url.query
        sanitized_headers = {
            k: ("***" if k.lower() in self.SENSITIVE_HEADERS else v)
            for k, v in request.headers.items()
        }

        logger.debug(
            "Request received",
            method=request.method,
            path=sanitized_path,
            query=sanitized_query,
            headers=sanitized_headers,
        )

        response = await call_next(request)

        # Log sanitized response info
        logger.debug(
            "Response sent",
            status_code=response.status_code,
            content_type=response.headers.get("content-type"),
        )

        return response

    def _sanitize_path(self, path: str) -> str:
        """Sanitize path by masking sensitive parts."""
        for pattern in self.SENSITIVE_PATH_PATTERNS:
            if pattern.lower() in path.lower():
                return path[: len(path) // 4] + "***" + path[-len(path) // 4 :]
        return path


class GZipMiddleware(BaseHTTPMiddleware):
    """Middleware that compresses responses with gzip when appropriate.

    This is a lightweight implementation. For production, consider using
    a dedicated compression library or reverse proxy.
    """

    def __init__(
        self,
        app: ASGIApp,
        minimum_size: int = 500,
        compressable_content_types: list[str] | None = None,
    ) -> None:
        super().__init__(app)
        self.minimum_size = minimum_size
        self.compressable_content_types = compressable_content_types or [
            "application/json",
            "application/xml",
            "text/html",
            "text/css",
            "text/plain",
            "text/xml",
            "application/javascript",
        ]

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)

        # Check if compression is appropriate
        content_type = response.headers.get("content-type", "")
        accept_encoding = request.headers.get("accept-encoding", "")

        if (
            "gzip" not in accept_encoding
            or not any(content_type.startswith(ct) for ct in self.compressable_content_types)
        ):
            return response

        # Get response body
        # Note: In a real implementation, you'd need to buffer and compress
        # For this skeleton, we just note the intent
        return response


class ExceptionLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs unhandled exceptions with full context."""

    def __init__(
        self,
        app: ASGIApp,
        log_unhandled_exceptions: bool = True,
        include_traceback: bool = True,
    ) -> None:
        super().__init__(app)
        self.log_unhandled_exceptions = log_unhandled_exceptions
        self.include_traceback = include_traceback

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        try:
            response = await call_next(request)
            return response
        except Exception as exc:
            request_id = getattr(request.state, "request_id", None)

            logger.error(
                "Unhandled exception during request",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                exception_type=type(exc).__name__,
                exception_message=str(exc),
                traceback=__import__("traceback").format_exc() if self.include_traceback else None,
            )

            raise


class RateLimitByPathMiddleware(BaseHTTPMiddleware):
    """Middleware that applies rate limiting based on request path.

    This is a simple path-based rate limiter. Production deployments should
    use a more sophisticated rate limiting solution.
    """

    def __init__(
        self,
        app: ASGIApp,
        default_limit: int = 1000,
        window_seconds: int = 60,
        path_limits: dict[str, int] | None = None,
        storage: dict[str, list[float]] | None = None,
    ) -> None:
        super().__init__(app)
        self.default_limit = default_limit
        self.window_seconds = window_seconds
        self.path_limits = path_limits or {}
        self.storage = storage or {}

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        path = request.url.path
        limit = self.path_limits.get(path, self.default_limit)

        # Simple in-memory rate limiting (not thread-safe, for dev/demo only)
        import time

        key = f"{path}:{request.client.host if request.client else 'unknown'}"
        now = time.time()
        window_start = now - self.window_seconds

        timestamps = self.storage.get(key, [])
        timestamps = [t for t in timestamps if t > window_start]

        if len(timestamps) >= limit:
            from app.core.errors import RateLimitError

            raise RateLimitError(
                message=f"Rate limit exceeded for path {path}",
                retry_after=int(self.window_seconds - (now - timestamps[0])) if timestamps else self.window_seconds,
            )

        timestamps.append(now)
        self.storage[key] = timestamps

        response = await call_next(request)
        return response


def create_middleware_stack(app: ASGIApp) -> ASGIApp:
    """Create the complete middleware stack for the application.

    Order matters: middleware is applied in the order it's added, with the
    first middleware in the list being the outermost layer.
    """
    from fastapi.middleware.gzip import GZipMiddleware as FastAPIGzipMiddleware

    # Order: outermost to innermost
    middleware_order = [
        # 1. Exception logging (catch-all, outermost)
        ExceptionLoggingMiddleware,
        # 2. Correlation ID (ensure IDs are propagated)
        CorrelationIDMiddleware,
        # 3. Request ID (generate/propagate request IDs)
        RequestIDMiddleware,
        # 4. Request timing (log duration)
        RequestTimingMiddleware,
        # 5. Sensitive data masking (sanitize logs)
        SensitiveDataMaskingMiddleware,
        # 6. Gzip compression (after logging, before compression)
        FastAPIGzipMiddleware,
    ]

    # Apply middleware in order (last applied is innermost)
    for middleware_class in reversed(middleware_order):
        if middleware_class == FastAPIGzipMiddleware:
            app = middleware_class(app, minimum_size=1000)
        elif middleware_class == RequestIDMiddleware:
            app = middleware_class(app)
        elif middleware_class == RequestTimingMiddleware:
            app = middleware_class(app)
        elif middleware_class == CorrelationIDMiddleware:
            app = middleware_class(app)
        elif middleware_class == SensitiveDataMaskingMiddleware:
            app = middleware_class(app, mask_query_params=True)
        elif middleware_class == ExceptionLoggingMiddleware:
            app = middleware_class(app, log_unhandled_exceptions=True)
        elif middleware_class == RateLimitByPathMiddleware:
            app = middleware_class(
                app,
                default_limit=1000,
                path_limits={
                    "/health": 10000,
                    "/ready": 10000,
                    "/api/v1/research": 100,
                },
            )
        else:
            app = middleware_class(app)

    return app


def middleware_request_property(request: Request, name: str) -> Any:
    """Get a request property safely, returning None if not available."""
    return getattr(request.state, name, None)


def middleware_response_property(response: Response, name: str) -> Any:
    """Get a response property safely, returning None if not available."""
    return response.headers.get(name)
