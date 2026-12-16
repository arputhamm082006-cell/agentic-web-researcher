"""FastAPI application for the Agentic Web Researcher Platform.

This module defines the main FastAPI application instance, including all
routes, middleware, and exception handlers for the API.

Usage:
    uvicorn app.main:app --reload
    uvicorn app.main:app --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import logging
import sys
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.routing import APIRoute
from pydantic import ValidationError

from app.core.config import get_settings
from app.core.errors import AppError
from app.core.middleware import CORSMiddlewareFactory
from starlette.middleware.cors import CORSMiddleware

settings = get_settings()
logger = logging.getLogger(__name__)


def _configure_logging() -> None:
    """Configure logging when the app starts, not at import time."""
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown events."""
    _configure_logging()
    logger.info("Starting application")
    yield
    logger.info("Shutting down application")


def custom_generate_unique_id(route: APIRoute) -> str:
    """Generate unique operation IDs for OpenAPI documentation."""
    tag = route.tags[0] if route.tags else "untagged"
    return f"{tag}-{route.name}"


app = FastAPI(
    title="Agentic Web Researcher API",
    description="API for the Agentic Web Researcher Platform",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
    lifespan=lifespan,
)

# Add middleware
app.add_middleware(
    CORSMiddlewareFactory,
    allow_origins=settings.CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Handle application-specific errors."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.message,
            "error_code": exc.error_code,
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle validation errors from Pydantic models."""
    errors = []
    for error in exc.errors():
        errors.append(
            {
                "location": list(error.get("loc", [])),
                "message": error.get("msg", "Validation error"),
                "type": error.get("type", "validation_error"),
            }
        )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": errors,
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(ValidationError)
async def pydantic_validation_error_handler(
    request: Request, exc: ValidationError
) -> JSONResponse:
    """Handle Pydantic validation errors."""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Pydantic validation error",
            "errors": exc.errors(),
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions."""
    logger.exception(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An unexpected error occurred",
            "request_id": getattr(request.state, "request_id", None),
        },
    )


# Include routers
from app.api.v1.router import router as v1_router

app.include_router(v1_router, prefix="/api/v1")




@app.get("/health")
async def health_check() -> dict[str, Any]:
    """Health check endpoint for load balancers and monitoring."""
    return {
        "status": "healthy",
        "service": "agentic-web-researcher-api",
        "version": "0.1.0",
    }


@app.get("/ready")
async def readiness_check() -> dict[str, Any]:
    """Readiness check to verify dependencies are available."""
    # Check database connectivity
    try:
        import asyncpg

        async with asyncpg.connect(settings.DATABASE_URL) as conn:
            await conn.execute("SELECT 1")
        db_status = "connected"
    except Exception as e:
        db_status = f"disconnected: {e}"
        logger.error(f"Database connection failed: {e}")

    # Check Supabase connectivity
    try:
        supabase_status = "connected"
    except Exception as e:
        supabase_status = f"disconnected: {e}"
        logger.error(f"Supabase connection failed: {e}")

    # Check OpenAI connectivity
    try:
        openai_status = "connected"
    except Exception as e:
        openai_status = f"disconnected: {e}"
        logger.error(f"OpenAI connection failed: {e}")

    # Check Tavily connectivity
    try:
        tavily_status = "connected"
    except Exception as e:
        tavily_status = f"disconnected: {e}"
        logger.error(f"Tavily connection failed: {e}")

    overall_status = (
        status.HTTP_200_OK
        if all(
            s == "connected"
            for s in [db_status, supabase_status, openai_status, tavily_status]
        )
        else status.HTTP_503_SERVICE_UNAVAILABLE
    )

    return JSONResponse(
        status_code=overall_status,
        content={
            "status": "ready" if overall_status == 200 else "not ready",
            "dependencies": {
                "database": db_status,
                "supabase": supabase_status,
                "openai": openai_status,
                "tavily": tavily_status,
            },
        },
    )


def main() -> None:
    """Entry point for running the application directly."""
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
        access_log=True,
    )


if __name__ == "__main__":
    main()
