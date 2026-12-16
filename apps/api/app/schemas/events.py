"""Pydantic schemas for event streaming."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class ResearchEvent(BaseModel):
    """Model for research progress events."""

    event_type: str = Field(
        ...,
        description="Type of event (e.g., 'research_started', 'progress_update', 'research_completed')",
    )
    research_id: str = Field(..., description="Unique research identifier")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Event timestamp",
    )
    data: dict[str, Any] = Field(
        default_factory=dict, description="Event-specific data payload"
    )
    sequence: int = Field(..., description="Monotonically increasing sequence number")

    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "progress_update",
                "research_id": "res_123",
                "timestamp": "2024-01-15T10:30:00Z",
                "data": {
                    "status": "in_progress",
                    "progress_percentage": 45,
                    "current_step": "analyzing_sources",
                    "message": "Analyzing 45 sources",
                },
                "sequence": 42,
            }
        }


class EventStreamResponse(BaseModel):
    """Model for SSE formatted event messages."""

    event: str | None = Field(None, description="Event type identifier")
    id: int | None = Field(None, description="Event sequence ID")
    retry: int | None = Field(None, description="Reconnection retry interval in milliseconds")
    data: str = Field(..., description="JSON-encoded event data")


class ProgressUpdate(BaseModel):
    """Model for progress update events."""

    status: str = Field(..., description="Current status")
    progress_percentage: float = Field(
        ..., ge=0.0, le=100.0, description="Progress percentage (0-100)"
    )
    current_step: str = Field(..., description="Current processing step")
    message: str = Field(..., description="Progress message")
    details: dict[str, Any] | None = Field(None, description="Additional details")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "in_progress",
                "progress_percentage": 45.5,
                "current_step": "analyzing_sources",
                "message": "Analyzing 45 sources",
                "details": {"sources_processed": 45, "total_sources": 100},
            }
        }


class StatusChange(BaseModel):
    """Model for status change events."""

    research_id: str = Field(..., description="Research ID")
    old_status: str = Field(..., description="Previous status")
    new_status: str = Field(..., description="New status")
    message: str | None = Field(None, description="Status change message")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Status change timestamp",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "old_status": "pending",
                "new_status": "in_progress",
                "message": "Research started processing",
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }


class ErrorEvent(BaseModel):
    """Model for error events."""

    error_type: str = Field(..., description="Type of error")
    error_message: str = Field(..., description="Error message")
    error_details: dict[str, Any] | None = Field(None, description="Additional error details")
    recoverable: bool = Field(
        ...,
        description="Whether the error is recoverable",
    )
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Error timestamp",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "error_type": "API_TIMEOUT",
                "error_message": "External API request timed out after 30 seconds",
                "error_details": {"endpoint": "https://api.example.com/search", "timeout": 30},
                "recoverable": True,
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }


class HeartbeatEvent(BaseModel):
    """Model for heartbeat events."""

    type: str = Field(default="heartbeat", description="Event type")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Heartbeat timestamp",
    )
    research_id: str | None = Field(None, description="Research ID if applicable")

    class Config:
        json_schema_extra = {
            "example": {
                "type": "heartbeat",
                "timestamp": "2024-01-15T10:30:00Z",
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
            }
        }
