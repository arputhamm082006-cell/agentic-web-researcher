"""Event streaming API for real-time research progress updates.

This module provides Server-Sent Events (SSE) endpoints for streaming
real-time updates about research progress, agent activities, and status changes.
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from datetime import datetime, timezone
from typing import Any, AsyncGenerator, Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, StreamingResponse, status
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.core.logging import get_logger, request_id_ctx
from app.core.security import verify_token
from .deps import CurrentToken, CurrentUserID, RequestID

logger = get_logger("app.api.v1.events")
router = APIRouter()

settings = get_settings()

# In-memory event queue for demo purposes
# In production, this would be backed by Redis, Kafka, or a similar message broker
event_queues: dict[str, asyncio.Queue] = {}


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


async def event_stream_generator(
    research_id: str,
    request_id: str,
    current_user_id: str,
) -> AsyncGenerator[str, None]:
    """Generate SSE stream for a specific research project.

    This generator yields SSE-formatted messages for the specified research
    project. It maintains a queue for each research project and sends events
    as they occur.
    """
    queue = asyncio.Queue()
    event_queues[research_id] = queue

    sequence = 0
    heartbeat_interval = 30  # seconds

    try:
        while True:
            # Send heartbeat to keep connection alive
            if sequence % 10 == 0:  # Every 10 events or on first event
                heartbeat = EventStreamResponse(
                    event="heartbeat",
                    id=sequence,
                    retry=heartbeat_interval * 1000,
                    data=json.dumps({
                        "type": "heartbeat",
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    }),
                )
                yield f"event: heartbeat\nid: {sequence}\nretry: {heartbeat_interval * 1000}\ndata: {json.dumps({'type': 'heartbeat', 'timestamp': datetime.now(timezone.utc).isoformat()})}\n\n"

            try:
                # Wait for next event with timeout for heartbeat
                event = await asyncio.wait_for(queue.get(), timeout=heartbeat_interval)
                sequence += 1

                # Format SSE message
                event_data = {
                    "event_type": event.get("event_type", "unknown"),
                    "research_id": research_id,
                    "timestamp": event.get("timestamp", datetime.now(timezone.utc).isoformat()),
                    "data": event.get("data", {}),
                    "sequence": sequence,
                }

                event_response = EventStreamResponse(
                    event=event.get("event_type"),
                    id=sequence,
                    data=json.dumps(event_data),
                )

                # Build SSE message manually for compatibility
                sse_message = f"event: {event.get('event_type', 'message')}\n"
                sse_message += f"id: {sequence}\n"
                sse_message += f"data: {json.dumps(event_data)}\n\n"

                logger.debug(
                    " SSE event sent",
                    request_id=request_id,
                    research_id=research_id,
                    event_type=event.get("event_type"),
                    sequence=sequence,
                )

                yield sse_message

            except asyncio.TimeoutError:
                # Send heartbeat on timeout
                heartbeat_data = {
                    "type": "heartbeat",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "research_id": research_id,
                }
                sse_message = (
                    f"event: heartbeat\n"
                    f"id: {sequence}\n"
                    f"retry: {heartbeat_interval * 1000}\n"
                    f"data: {json.dumps(heartbeat_data)}\n\n"
                )
                yield sse_message
                sequence += 1

    except asyncio.CancelledError:
        logger.info(
            "Event stream cancelled",
            request_id=request_id,
            research_id=research_id,
        )
    except Exception as e:
        logger.error(
            "Event stream error",
            request_id=request_id,
            research_id=research_id,
            error=str(e),
            error_type=type(e).__name__,
        )
        # Send error event
        error_data = {
            "type": "error",
            "message": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        sse_message = (
            f"event: error\n"
            f"id: {sequence}\n"
            f"data: {json.dumps(error_data)}\n\n"
        )
        yield sse_message
    finally:
        # Clean up queue
        if research_id in event_queues:
            del event_queues[research_id]


async def publish_event(
    research_id: str,
    event_type: str,
    data: dict[str, Any],
    request_id: str,
) -> None:
    """Publish an event to the research project's event queue.

    This function is called by the research processing pipeline to notify
    subscribers about progress updates.
    """
    if research_id not in event_queues:
        logger.debug(
            "No subscribers for research event",
            request_id=request_id,
            research_id=research_id,
            event_type=event_type,
        )
        return

    queue = event_queues[research_id]
    event = {
        "event_type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": data,
    }

    try:
        await queue.put(event)
        logger.debug(
            "Event published",
            request_id=request_id,
            research_id=research_id,
            event_type=event_type,
        )
    except asyncio.QueueFull:
        logger.warning(
            "Event queue full, dropping event",
            request_id=request_id,
            research_id=research_id,
            event_type=event_type,
        )


@router.get(
    "/research/{research_id}/events",
    tags=["events"],
    summary="Stream research events",
    description="SSE endpoint for streaming real-time research progress events.",
    responses={
        200: {
            "description": "Event stream established",
            "content": {
                "text/event-stream": {
                    "schema": {
                        "type": "string",
                        "description": "SSE formatted event stream",
                    }
                }
            },
        },
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Research not found"},
    },
)
async def stream_research_events(
    request: Request,
    research_id: str,
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> StreamingResponse:
    """Stream real-time events for a research project.

    Establishes a Server-Sent Events connection that streams progress updates,
    status changes, and other events related to the specified research project.
    """
    # Validate research ID
    if not research_id or not research_id.startswith("research-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid research ID format",
        )

    # In a real implementation, verify the research exists and user has access
    # research = research_store.get(research_id)
    # if not research:
    #     raise HTTPException(status_code=404, detail=f"Research not found: {research_id}")
    # if research["created_by"] != current_user_id:
    #     raise HTTPException(status_code=403, detail="Access denied")

    # Create event stream generator
    generator = event_stream_generator(research_id, request_id, current_user_id)

    # Set up streaming response
    response = StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
            "X-Request-Id": request_id,
        },
    )

    logger.info(
        "Event stream established",
        request_id=request_id,
        research_id=research_id,
        user_id=current_user_id,
    )

    return response


@router.post(
    "/research/{research_id}/events",
    tags=["events"],
    summary="Simulate research event",
    description="Simulate an event for testing the event stream. **Development only.**",
    responses={
        200: {"description": "Event simulated successfully"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Research not found"},
    },
)
async def simulate_research_event(
    request: Request,
    research_id: str,
    event_type: str = Query("progress_update", description="Type of event to simulate"),
    event_data: dict[str, Any] | None = None,
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> dict[str, Any]:
    """Simulate a research event for testing purposes.

    **This endpoint is for development and testing only.** In production,
    events are generated by the research processing pipeline.
    """
    # Validate research ID
    if not research_id or not research_id.startswith("research-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid research ID format",
        )

    # Simulate event data if not provided
    if event_data is None:
        event_data = {
            "status": "in_progress",
            "progress_percentage": 50,
            "current_step": event_type,
            "message": f"Simulated {event_type} event",
        }

    # Publish event
    await publish_event(research_id, event_type, event_data, request_id)

    logger.info(
        "Simulated event published",
        request_id=request_id,
        research_id=research_id,
        event_type=event_type,
        user_id=current_user_id,
    )

    return {
        "success": True,
        "research_id": research_id,
        "event_type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


class ErrorResponse(BaseModel):
    """Standard error response model."""

    error: str = Field(..., description="Error message")
    code: str = Field(..., description="Error code")
    details: dict[str, Any] | None = Field(None, description="Additional error details")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Research not found",
                "code": "RESEARCH_NOT_FOUND",
                "details": {"research_id": "invalid-id"},
            }
        }
