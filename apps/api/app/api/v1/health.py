"""Health check API endpoints.

This module provides health check and readiness endpoints for monitoring
and load balancer configuration.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response
from pydantic import BaseModel

from app.core.logging import get_logger, request_id_ctx
from app.core.config import get_settings

from .deps import CurrentToken, RequestID

logger = get_logger("app.api.health")
router = APIRouter()

settings = get_settings()


@router.get(
    "/health",
    tags=["health"],
    summary="Health check",
    description="Returns the current health status of the API service.",
    responses={
        200: {
            "description": "Service is healthy",
            "content": {"application/json": {"example": {"status": "healthy"}}},
        },
        503: {
            "description": "Service is unhealthy",
            "content": {"application/json": {"example": {"status": "unhealthy"}}},
        },
    },
)
async def health_check(
    response: Response,
    request_id: RequestID,
) -> dict[str, object]:
    """Health check endpoint.

    Returns basic service health information including status and version.
    """
    # Record request timing
    import time

    start_time = time.time()

    health_data = {
        "status": "healthy",
        "version": settings.SERVICE_VERSION,
        "request_id": request_id,
    }

    logger.info(
        "Health check completed",
        request_id=request_id,
        duration_ms=round((time.time() - start_time) * 1000, 2),
    )

    response.headers["X-Request-Id"] = request_id
    return health_data


@router.get(
    "/health/ready",
    tags=["health"],
    summary="Readiness check",
    description="Returns detailed readiness information including component health.",
    responses={
        200: {
            "description": "Service is ready",
            "content": {
                "application/json": {
                    "example": {
                        "ready": True,
                        "version": "1.0.0",
                        "components": [
                            {"name": "database", "status": "healthy", "latency_ms": 12},
                            {
                                "name": "cache",
                                "status": "healthy",
                                "latency_ms": 2,
                            },
                        ],
                    }
                }
            },
        },
        503: {
            "description": "Service is not ready",
            "content": {
                "application/json": {
                    "example": {
                        "ready": False,
                        "version": "1.0.0",
                        "components": [
                            {
                                "name": "database",
                                "status": "unhealthy",
                                "error": "Connection timeout",
                            }
                        ],
                    }
                }
            },
        },
    },
)
async def readiness_check(
    response: Response,
    request_id: RequestID,
) -> dict[str, object]:
    """Readiness check endpoint.

    Returns detailed readiness information including component health status.
    Used by load balancers to determine if the service can accept traffic.
    """
    import time

    start_time = time.time()

    # Check individual components
    components = []

    # Database check
    try:
        # Placeholder: add actual database connectivity check
        db_healthy = True
        db_latency = 0
    except Exception as e:
        db_healthy = False
        db_latency = 0
        logger.error("Database health check failed", error=str(e), request_id=request_id)

    components.append(
        {
            "name": "database",
            "status": "healthy" if db_healthy else "unhealthy",
            "latency_ms": db_latency,
            "error": "Database connection failed" if not db_healthy else None,
        }
    )

    # Cache check
    try:
        # Placeholder: add actual cache connectivity check
        cache_healthy = True
        cache_latency = 0
    except Exception as e:
        cache_healthy = False
        cache_latency = 0
        logger.error("Cache health check failed", error=str(e), request_id=request_id)

    components.append(
        {
            "name": "cache",
            "status": "healthy" if cache_healthy else "unhealthy",
            "latency_ms": cache_latency,
            "error": "Cache connection failed" if not cache_healthy else None,
        }
    )

    # Overall readiness
    all_healthy = all(c["status"] == "healthy" for c in components)
    ready = all_healthy

    readiness_data = {
        "ready": ready,
        "version": settings.SERVICE_VERSION,
        "request_id": request_id,
        "components": components,
    }

    if not ready:
        response.status_code = 503
        logger.warning(
            "Readiness check failed",
            request_id=request_id,
            duration_ms=round((time.time() - start_time) * 1000, 2),
            components=components,
        )
    else:
        logger.info(
            "Readiness check passed",
            request_id=request_id,
            duration_ms=round((time.time() - start_time) * 1000, 2),
            components=components,
        )

    response.headers["X-Request-Id"] = request_id
    return readiness_data


@router.get(
    "/health/live",
    tags=["health"],
    summary="Liveness check",
    description="Returns liveness status. Used by Kubernetes and other orchestrators.",
    responses={
        200: {
            "description": "Service is alive",
            "content": {"application/json": {"example": {"alive": True}}},
        }
    },
)
async def liveness_check(
    response: Response,
    request_id: RequestID,
) -> dict[str, object]:
    """Liveness check endpoint.

    Returns liveness status. This should return 200 as long as the process
    is running, even if the service is temporarily degraded.
    """
    response.headers["X-Request-Id"] = request_id
    return {"alive": True, "request_id": request_id}
