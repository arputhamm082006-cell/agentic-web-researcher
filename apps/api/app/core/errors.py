"""Centralized error handling for the Agentic Web Researcher Platform.

This module defines custom exception classes for handling various error
conditions throughout the application, including validation errors,
authentication failures, rate limiting, and service errors.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class ErrorCode(str, Enum):
    """Standard error codes for the application."""

    # Validation errors
    VALIDATION_ERROR = "VALIDATION_ERROR"
    INVALID_INPUT = "INVALID_INPUT"
    MISSING_REQUIRED_FIELD = "MISSING_REQUIRED_FIELD"
    INVALID_FORMAT = "INVALID_FORMAT"
    INVALID_RANGE = "INVALID_RANGE"
    INVALID_ENUM_VALUE = "INVALID_ENUM_VALUE"

    # Authentication errors
    AUTHENTICATION_FAILED = "AUTHENTICATION_FAILED"
    UNAUTHORIZED = "UNAUTHORIZED"
    INVALID_TOKEN = "INVALID_TOKEN"
    EXPIRED_TOKEN = "EXPIRED_TOKEN"
    TOKEN_REVOKED = "TOKEN_REVOKED"
    INSUFFICIENT_PERMISSIONS = "INSUFFICIENT_PERMISSIONS"

    # Authorization errors
    FORBIDDEN = "FORBIDDEN"
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    RESOURCE_CONFLICT = "RESOURCE_CONFLICT"

    # Rate limiting
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
    RATE_LIMIT_WINDOW_EXCEEDED = "RATE_LIMIT_WINDOW_EXCEEDED"

    # Service errors
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
    SERVICE_TIMEOUT = "SERVICE_TIMEOUT"
    SERVICE_ERROR = "SERVICE_ERROR"
    EXTERNAL_SERVICE_ERROR = "EXTERNAL_SERVICE_ERROR"
    UPSTREAM_SERVICE_ERROR = "UPSTREAM_SERVICE_ERROR"

    # Research errors
    RESEARCH_NOT_FOUND = "RESEARCH_NOT_FOUND"
    RESEARCH_ALREADY_COMPLETED = "RESEARCH_ALREADY_COMPLETED"
    RESEARCH_CANCELLED = "RESEARCH_CANCELLED"
    RESEARCH_FAILED = "RESEARCH_FAILED"
    RESEARCH_TIMEOUT = "RESEARCH_TIMEOUT"
    RESEARCH_QUOTA_EXCEEDED = "RESEARCH_QUOTA_EXCEEDED"
    RESEARCH_NOT_AUTHORIZED = "RESEARCH_NOT_AUTHORIZED"

    # LLM errors
    LLM_RATE_LIMIT_EXCEEDED = "LLM_RATE_LIMIT_EXCEEDED"
    LLM_MODEL_UNAVAILABLE = "LLM_MODEL_UNAVAILABLE"
    LLM_RESPONSE_PARSE_ERROR = "LLM_RESPONSE_PARSE_ERROR"
    LLM_CONTEXT_TOO_LONG = "LLM_CONTEXT_TOO_LONG"

    # Search errors
    SEARCH_RATE_LIMIT_EXCEEDED = "SEARCH_RATE_LIMIT_EXCEEDED"
    SEARCH_QUERY_TOO_LONG = "SEARCH_QUERY_TOO_LONG"
    SEARCH_NO_RESULTS = "SEARCH_NO_RESULTS"

    # Export errors
    EXPORT_NOT_FOUND = "EXPORT_NOT_FOUND"
    EXPORT_GENERATION_FAILED = "EXPORT_GENERATION_FAILED"
    EXPORT_FORMAT_NOT_SUPPORTED = "EXPORT_FORMAT_NOT_SUPPORTED"

    # Internal errors
    INTERNAL_ERROR = "INTERNAL_ERROR"
    UNEXPECTED_ERROR = "UNEXPECTED_ERROR"
    CONFIGURATION_ERROR = "CONFIGURATION_ERROR"


class AppError(Exception):
    """Base application error with status code and error code."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_code: ErrorCode | str | None = None,
        details: dict[str, Any] | None = None,
        retryable: bool = False,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or ErrorCode.INTERNAL_ERROR
        self.details = details or {}
        self.retryable = retryable
        super().__init__(message)

    def to_dict(self) -> dict[str, Any]:
        """Convert error to dictionary for API response."""
        return {
            "error_code": self.error_code,
            "message": self.message,
            "status_code": self.status_code,
            "details": self.details,
            "retryable": self.retryable,
        }


class ValidationError(AppError):
    """Validation error for invalid input."""

    def __init__(
        self,
        message: str,
        field: str | None = None,
        value: Any = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        error_details = details or {}
        if field:
            error_details["field"] = field
        if value is not None:
            error_details["value"] = value

        super().__init__(
            message=message,
            status_code=422,
            error_code=ErrorCode.VALIDATION_ERROR,
            details=error_details,
            retryable=False,
        )


class AuthenticationError(AppError):
    """Authentication error for failed authentication."""

    def __init__(
        self,
        message: str = "Authentication failed",
        error_code: ErrorCode = ErrorCode.AUTHENTICATION_FAILED,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=401,
            error_code=error_code,
            details=details,
            retryable=False,
        )


class AuthorizationError(AppError):
    """Authorization error for insufficient permissions."""

    def __init__(
        self,
        message: str = "Access denied",
        error_code: ErrorCode = ErrorCode.FORBIDDEN,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=403,
            error_code=error_code,
            details=details,
            retryable=False,
        )


class NotFoundError(AppError):
    """Resource not found error."""

    def __init__(
        self,
        resource_type: str,
        resource_id: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        message = f"{resource_type} not found"
        if resource_id:
            message += f": {resource_id}"

        super().__init__(
            message=message,
            status_code=404,
            error_code=ErrorCode.RESOURCE_NOT_FOUND,
            details=details or {"resource_type": resource_type, "resource_id": resource_id},
            retryable=False,
        )


class ConflictError(AppError):
    """Resource conflict error."""

    def __init__(
        self,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=409,
            error_code=ErrorCode.RESOURCE_CONFLICT,
            details=details,
            retryable=False,
        )


class RateLimitError(AppError):
    """Rate limit exceeded error."""

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        error_details = details or {}
        if retry_after is not None:
            error_details["retry_after_seconds"] = retry_after

        super().__init__(
            message=message,
            status_code=429,
            error_code=ErrorCode.RATE_LIMIT_EXCEEDED,
            details=error_details,
            retryable=True,
        )


class ServiceUnavailableError(AppError):
    """Service unavailable error."""

    def __init__(
        self,
        message: str = "Service unavailable",
        retry_after: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        error_details = details or {}
        if retry_after is not None:
            error_details["retry_after_seconds"] = retry_after

        super().__init__(
            message=message,
            status_code=503,
            error_code=ErrorCode.SERVICE_UNAVAILABLE,
            details=error_details,
            retryable=True,
        )


class ServiceTimeoutError(AppError):
    """Service timeout error."""

    def __init__(
        self,
        message: str = "Service timeout",
        timeout_seconds: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        error_details = details or {}
        if timeout_seconds is not None:
            error_details["timeout_seconds"] = timeout_seconds

        super().__init__(
            message=message,
            status_code=504,
            error_code=ErrorCode.SERVICE_TIMEOUT,
            details=error_details,
            retryable=True,
        )


class ExternalServiceError(AppError):
    """External service error."""

    def __init__(
        self,
        service_name: str,
        message: str,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        error_details = details or {}
        error_details["service"] = service_name
        if status_code is not None:
            error_details["upstream_status_code"] = status_code

        super().__init__(
            message=message,
            status_code=status_code or 502,
            error_code=ErrorCode.EXTERNAL_SERVICE_ERROR,
            details=error_details,
            retryable=True,
        )


class ResearchError(AppError):
    """Research operation error."""

    def __init__(
        self,
        message: str,
        research_id: str | None = None,
        error_code: ErrorCode = ErrorCode.RESEARCH_FAILED,
        details: dict[str, Any] | None = None,
    ) -> None:
        error_details = details or {}
        if research_id:
            error_details["research_id"] = research_id

        super().__init__(
            message=message,
            status_code=400,
            error_code=error_code,
            details=error_details,
            retryable=False,
        )


class LLMsError(AppError):
    """LLM service error."""

    def __init__(
        self,
        message: str,
        model: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        error_details = details or {}
        if model:
            error_details["model"] = model

        super().__init__(
            message=message,
            status_code=502,
            error_code=ErrorCode.LLM_SERVICE_ERROR,
            details=error_details,
            retryable=True,
        )


class SearchError(AppError):
    """Search service error."""

    def __init__(
        self,
        message: str,
        query: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        error_details = details or {}
        if query:
            error_details["query"] = query

        super().__init__(
            message=message,
            status_code=422,
            error_code=ErrorCode.SEARCH_ERROR,
            details=error_details,
            retryable=True,
        )


class ExportError(AppError):
    """Export generation error."""

    def __init__(
        self,
        message: str,
        export_id: str | None = None,
        format: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        error_details = details or {}
        if export_id:
            error_details["export_id"] = export_id
        if format:
            error_details["format"] = format

        super().__init__(
            message=message,
            status_code=500,
            error_code=ErrorCode.EXPORT_GENERATION_FAILED,
            details=error_details,
            retryable=False,
        )


class ConfigurationError(AppError):
    """Configuration error."""

    def __init__(
        self,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=500,
            error_code=ErrorCode.CONFIGURATION_ERROR,
            details=details,
            retryable=False,
        )


class InternalError(AppError):
    """Internal server error."""

    def __init__(
        self,
        message: str = "Internal server error",
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=500,
            error_code=ErrorCode.INTERNAL_ERROR,
            details=details,
            retryable=False,
        )


class UnexpectedError(AppError):
    """Unexpected error that should be logged and investigated."""

    def __init__(
        self,
        message: str = "An unexpected error occurred",
        original_exception: Exception | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        error_details = details or {}
        if original_exception:
            error_details["original_exception_type"] = type(original_exception).__name__
            error_details["original_exception_message"] = str(original_exception)

        super().__init__(
            message=message,
            status_code=500,
            error_code=ErrorCode.UNEXPECTED_ERROR,
            details=error_details,
            retryable=False,
        )
