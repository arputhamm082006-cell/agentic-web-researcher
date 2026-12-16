"""Pydantic schemas for health check endpoints.

This module defines request and response models for health check operations.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class HealthStatus(BaseModel):
    """Health status response model."""

    status: str = Field(
        description="Overall health status: 'healthy', 'degraded', or 'unhealthy'"
    )
    version: str = Field(description="API version")
    timestamp: str = Field(description="ISO 8601 timestamp of the health check")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }


class ComponentHealth(BaseModel):
    """Health status of an individual component."""

    name: str = Field(description="Component name")
    status: str = Field(description="Component status: 'healthy', 'degraded', or 'unhealthy'")
    latency_ms: int | None = Field(
        default=None, description="Response latency in milliseconds"
    )
    message: str | None = Field(default=None, description="Additional status message")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "database",
                "status": "healthy",
                "latency_ms": 12,
                "message": "Connection pool: 5/10 active",
            }
        }


class HealthResponse(BaseModel):
    """Full health check response."""

    status: str = Field(description="Overall health status")
    version: str = Field(description="API version")
    timestamp: str = Field(description="ISO 8601 timestamp")
    components: list[ComponentHealth] = Field(
        description="Health status of individual components"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "timestamp": "2024-01-15T10:30:00Z",
                "components": [
                    {
                        "name": "database",
                        "status": "healthy",
                        "latency_ms": 12,
                        "message": None,
                    },
                    {
                        "name": "cache",
                        "status": "healthy",
                        "latency_ms": 2,
                        "message": None,
                    },
                    {
                        "name": "external-api",
                        "status": "degraded",
                        "latency_ms": 5000,
                        "message": "High latency detected",
                    },
                ],
            }
        }


class HealthComponent(BaseModel):
    """Individual health component check result."""

    name: str = Field(description="Component name")
    healthy: bool = Field(description="Whether the component is healthy")
    latency_ms: int | None = Field(
        default=None, description="Response latency in milliseconds"
    )
    error: str | None = Field(default=None, description="Error message if unhealthy")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "database",
                "healthy": True,
                "latency_ms": 12,
                "error": None,
            }
        }


class ReadinessResponse(BaseModel):
    """Readiness check response."""

    ready: bool = Field(description="Whether the service is ready to accept traffic")
    components: list[HealthComponent] = Field(
        description="Health status of individual components"
    )
    message: str | None = Field(
        default=None, description="Additional readiness information"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "ready": True,
                "components": [
                    {
                        "name": "database",
                        "healthy": True,
                        "latency_ms": 12,
                        "error": None,
                    },
                    {
                        "name": "cache",
                        "healthy": True,
                        "latency_ms": 2,
                        "error": None,
                    },
                ],
                "message": "All components healthy",
            }
        }
