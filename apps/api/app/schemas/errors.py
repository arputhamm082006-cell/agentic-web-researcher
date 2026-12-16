"""Pydantic schemas for error responses."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Model for individual error details."""

    field: str | None = Field(None, description="Field or location of the error")
    message: str = Field(..., description="Error message")
    code: str | None = Field(None, description="Error code")
    value: Any | None = Field(None, description="Invalid value that caused the error")
    expected: Any | None = Field(None, description="Expected value or constraint")

    class Config:
        json_schema_extra = {
            "example": {
                "field": "title",
                "message": "Title must be at least 1 character",
                "code": "FIELD_TOO_SHORT",
                "value": "",
                "expected": "string with length >= 1",
            }
        }


class ErrorResponse(BaseModel):
    """Standard error response model."""

    error: str = Field(..., description="Error message")
    code: str = Field(..., description="Error code")
    details: list[ErrorDetail] | None = Field(
        None,
        description="List of specific error details",
    )
    request_id: str | None = Field(
        None,
        description="Request ID for tracing",
    )
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Error timestamp",
    )
    documentation_url: str | None = Field(
        None,
        description="URL to documentation for this error",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Validation error",
                "code": "VALIDATION_ERROR",
                "details": [
                    {
                        "field": "title",
                        "message": "Title must be at least 1 character",
                        "code": "FIELD_TOO_SHORT",
                        "value": "",
                        "expected": "string with length >= 1",
                    },
                    {
                        "field": "query",
                        "message": "Query is required",
                        "code": "FIELD_REQUIRED",
                        "value": None,
                        "expected": "non-empty string",
                    },
                ],
                "request_id": "req_123456",
                "timestamp": "2024-01-15T10:30:00Z",
                "documentation_url": "https://docs.example.com/errors/VALIDATION_ERROR",
            }
        }


class ValidationErrorResponse(ErrorResponse):
    """Validation error response."""

    error: str = Field(default="Validation error", description="Error message")
    code: str = Field(default="VALIDATION_ERROR", description="Error code")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Validation error",
                "code": "VALIDATION_ERROR",
                "details": [
                    {
                        "field": "email",
                        "message": "Invalid email format",
                        "code": "INVALID_EMAIL",
                        "value": "not-an-email",
                        "expected": "valid email address",
                    }
                ],
                "request_id": "req_123456",
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }


class NotFoundErrorResponse(ErrorResponse):
    """Not found error response."""

    error: str = Field(default="Resource not found", description="Error message")
    code: str = Field(default="NOT_FOUND", description="Error code")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Resource not found",
                "code": "NOT_FOUND",
                "details": [
                    {
                        "field": "research_id",
                        "message": "Research with ID 'invalid-id' not found",
                        "code": "RESEARCH_NOT_FOUND",
                        "value": "invalid-id",
                        "expected": "valid research ID",
                    }
                ],
                "request_id": "req_123456",
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }


class AuthorizationErrorResponse(ErrorResponse):
    """Authorization error response."""

    error: str = Field(default="Access denied", description="Error message")
    code: str = Field(default="AUTHORIZATION_ERROR", description="Error code")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Access denied",
                "code": "AUTHORIZATION_ERROR",
                "details": [
                    {
                        "field": "resource",
                        "message": "You do not have permission to access this resource",
                        "code": "FORBIDDEN",
                        "value": None,
                        "expected": "user with appropriate permissions",
                    }
                ],
                "request_id": "req_123456",
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }


class RateLimitErrorResponse(ErrorResponse):
    """Rate limit error response."""

    error: str = Field(default="Rate limit exceeded", description="Error message")
    code: str = Field(default="RATE_LIMIT_EXCEEDED", description="Error code")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Rate limit exceeded",
                "code": "RATE_LIMIT_EXCEEDED",
                "details": [
                    {
                        "field": "rate_limit",
                        "message": "Too many requests. Please retry after the specified time.",
                        "code": "RATE_LIMIT_EXCEEDED",
                        "value": None,
                        "expected": None,
                    },
                    {
                        "field": "retry_after",
                        "message": "Retry after this many seconds",
                        "code": "RETRY_AFTER",
                        "value": 60,
                        "expected": None,
                    },
                ],
                "request_id": "req_123456",
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }


class IntegrationErrorResponse(ErrorResponse):
    """Integration error response."""

    error: str = Field(default="Integration error", description="Error message")
    code: str = Field(default="INTEGRATION_ERROR", description="Error code")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Integration error",
                "code": "INTEGRATION_ERROR",
                "details": [
                    {
                        "field": "external_service",
                        "message": "Failed to connect to external service",
                        "code": "CONNECTION_FAILED",
                        "value": None,
                        "expected": None,
                    },
                    {
                        "field": "service_name",
                        "message": "Service name",
                        "code": "SERVICE_NAME",
                        "value": "example-service",
                        "expected": None,
                    },
                ],
                "request_id": "req_123456",
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }
