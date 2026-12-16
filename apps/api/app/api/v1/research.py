"""Research API endpoints for the Agentic Web Researcher Platform.

This module handles the creation, retrieval, updating, and deletion
of research projects and their associated data.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.core.logging import get_logger, request_id_ctx
from app.core.security import verify_token
from .deps import CurrentToken, RequestID

logger = get_logger("app.api.v1.research")
router = APIRouter()

settings = get_settings()


class ResearchCreateRequest(BaseModel):
    """Request model for creating a new research project."""

    title: str = Field(..., min_length=1, max_length=200, description="Research title")
    description: str | None = Field(
        None, max_length=2000, description="Optional research description"
    )
    query: str = Field(..., min_length=1, max_length=1000, description="Research query or topic")
    parameters: dict[str, Any] | None = Field(
        None, description="Optional research parameters or configuration"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Climate Change Research",
                "description": "Research on climate change impacts",
                "query": "What are the main impacts of climate change on coastal cities?",
                "parameters": {"depth": "comprehensive", "sources": 10},
            }
        }


class ResearchUpdateRequest(BaseModel):
    """Request model for updating an existing research project."""

    title: str | None = Field(
        None, min_length=1, max_length=200, description="Updated research title"
    )
    description: str | None = Field(
        None, max_length=2000, description="Updated research description"
    )
    status: str | None = Field(
        None,
        description="Updated research status (e.g., 'pending', 'in_progress', 'completed', 'cancelled')",
    )
    parameters: dict[str, Any] | None = Field(
        None, description="Updated research parameters"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Updated Climate Research Title",
                "description": "Updated description",
                "status": "in_progress",
            }
        }


class ResearchResponse(BaseModel):
    """Response model for a research project."""

    id: str = Field(..., description="Unique research identifier")
    title: str = Field(..., description="Research title")
    description: str | None = Field(None, description="Research description")
    query: str = Field(..., description="Research query")
    status: str = Field(..., description="Current research status")
    parameters: dict[str, Any] | None = Field(None, description="Research parameters")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: str = Field(..., description="User who created the research")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Climate Change Research",
                "description": "Research on climate change impacts",
                "query": "What are the main impacts of climate change on coastal cities?",
                "status": "in_progress",
                "parameters": {"depth": "comprehensive", "sources": 10},
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-15T10:30:00Z",
                "created_by": "user@example.com",
            }
        }


class ResearchListResponse(BaseModel):
    """Response model for a list of research projects."""

    items: list[ResearchResponse] = Field(..., description="List of research projects")
    total: int = Field(..., description="Total number of research projects")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    has_more: bool = Field(..., description="Whether there are more pages")

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "title": "Climate Change Research",
                        "description": "Research on climate change impacts",
                        "query": "What are the main impacts of climate change on coastal cities?",
                        "status": "in_progress",
                        "parameters": None,
                        "created_at": "2024-01-15T10:30:00Z",
                        "updated_at": "2024-01-15T10:30:00Z",
                        "created_by": "user@example.com",
                    }
                ],
                "total": 1,
                "page": 1,
                "page_size": 20,
                "has_more": False,
            }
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


# In-memory storage for demo purposes (in a real app, use a database)
research_store: dict[str, dict[str, Any]] = {}
research_counter: int = 0


def _generate_research_id() -> str:
    """Generate a unique research ID."""
    global research_counter
    research_counter += 1
    return f"research-{research_counter:06d}"


def _validate_status(status: str) -> str:
    """Validate and normalize research status."""
    valid_statuses = {"pending", "in_progress", "completed", "cancelled", "failed"}
    if status.lower() not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid status: {status}. Must be one of {valid_statuses}",
        )
    return status.lower()


async def get_authenticated_user(
    request: Request,
    current_user_id: CurrentUserID,
) -> str:
    """Dependency to get the authenticated user ID."""
    return current_user_id


@router.post(
    "/",
    response_model=ResearchResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {"description": "Research created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid request"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        422: {"model": ErrorResponse, "description": "Validation error"},
    },
)
async def create_research(
    request: Request,
    research_data: ResearchCreateRequest,
    request_id: RequestID,
) -> ResearchResponse:
    """Create a new research project.

    Creates a new research project with the provided title, description,
    query, and optional parameters. Returns the created research object.
    """
    # Preview slice: use a fixed local user until auth is wired.
    current_user_id = "preview-user"
    # Validate status if provided in parameters
    parameters = research_data.parameters or {}
    if "status" in parameters:
        _validate_status(parameters["status"])

    # Generate research ID
    research_id = _generate_research_id()

    # Create research object
    now = datetime.now(timezone.utc)
    research = {
        "id": research_id,
        "title": research_data.title,
        "description": research_data.description,
        "query": research_data.query,
        "status": parameters.get("status", "pending"),
        "parameters": parameters,
        "created_at": now,
        "updated_at": now,
        "created_by": current_user_id,
    }

    # Store research
    research_store[research_id] = research

    logger.info(
        "Research created",
        request_id=request_id,
        research_id=research_id,
        title=research_data.title,
        user_id=current_user_id,
    )

    return ResearchResponse(**research)


@router.get(
    "/",
    response_model=ResearchListResponse,
    responses={
        200: {"description": "List of research projects"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    },
)
async def list_research(
    request: Request,
    request_id: RequestID,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    status: str | None = Query(None, description="Filter by status"),
    search: str | None = Query(None, description="Search in title and description"),
) -> ResearchListResponse:
    """List research projects for the current user.

    Returns a paginated list of research projects created by the current user.
    Supports filtering by status and searching in title/description.
    """
    # For the preview slice, list all demo research without auth filtering.
    user_research = list(research_store.values())

    # Apply filters
    if status:
        status_lower = status.lower()
        user_research = [r for r in user_research if r["status"] == status_lower]

    if search:
        search_lower = search.lower()
        user_research = [
            r
            for r in user_research
            if search_lower in r["title"].lower()
            or (r["description"] and search_lower in r["description"].lower())
        ]

    # Sort by creation date (newest first)
    user_research.sort(key=lambda x: x["created_at"], reverse=True)

    # Apply pagination
    total = len(user_research)
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    paginated_research = user_research[start_idx:end_idx]
    has_more = end_idx < total

    logger.info(
        "Research list retrieved",
        request_id=request_id,
        total=total,
        page=page,
        page_size=page_size,
        returned=len(paginated_research),
    )

    return ResearchListResponse(
        items=[ResearchResponse(**r) for r in paginated_research],
        total=total,
        page=page,
        page_size=page_size,
        has_more=has_more,
    )


@router.get(
    "/{research_id}",
    response_model=ResearchResponse,
    responses={
        200: {"description": "Research project details"},
        404: {"model": ErrorResponse, "description": "Research not found"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    },
)
async def get_research(
    request: Request,
    research_id: str,
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> ResearchResponse:
    """Get a specific research project by ID.

    Returns the research project with the given ID. The current user must
    be the creator of the research.
    """
    # Validate research ID format
    if not research_id or not research_id.startswith("research-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid research ID format",
        )

    # Get research
    research = research_store.get(research_id)
    if not research:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Research not found: {research_id}",
        )

    # Check authorization
    if research["created_by"] != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view this research",
        )

    logger.info(
        "Research retrieved",
        request_id=request_id,
        research_id=research_id,
        user_id=current_user_id,
    )

    return ResearchResponse(**research)


@router.patch(
    "/{research_id}",
    response_model=ResearchResponse,
    responses={
        200: {"description": "Research updated successfully"},
        400: {"model": ErrorResponse, "description": "Invalid request"},
        404: {"model": ErrorResponse, "description": "Research not found"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    },
)
async def update_research(
    request: Request,
    research_id: str,
    update_data: ResearchUpdateRequest,
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> ResearchResponse:
    """Update an existing research project.

    Updates the research project with the provided data. Only the creator
    can update the research.
    """
    # Validate research ID format
    if not research_id or not research_id.startswith("research-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid research ID format",
        )

    # Get research
    research = research_store.get(research_id)
    if not research:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Research not found: {research_id}",
        )

    # Check authorization
    if research["created_by"] != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to update this research",
        )

    # Update fields
    update_dict = update_data.model_dump(exclude_unset=True)
    if "status" in update_dict:
        update_dict["status"] = _validate_status(update_dict["status"])

    # Apply updates
    for key, value in update_dict.items():
        if key != "created_by" and key != "created_at":
            research[key] = value

    # Update timestamp
    research["updated_at"] = datetime.now(timezone.utc)

    logger.info(
        "Research updated",
        request_id=request_id,
        research_id=research_id,
        user_id=current_user_id,
        updated_fields=list(update_dict.keys()),
    )

    return ResearchResponse(**research)


@router.delete(
    "/{research_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        204: {"description": "Research deleted successfully"},
        404: {"model": ErrorResponse, "description": "Research not found"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    },
)
async def delete_research(
    request: Request,
    research_id: str,
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> None:
    """Delete a research project.

    Deletes the research project with the given ID. Only the creator
    can delete the research.
    """
    # Validate research ID format
    if not research_id or not research_id.startswith("research-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid research ID format",
        )

    # Get research
    research = research_store.get(research_id)
    if not research:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Research not found: {research_id}",
        )

    # Check authorization
    if research["created_by"] != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to delete this research",
        )

    # Delete research
    del research_store[research_id]

    logger.info(
        "Research deleted",
        request_id=request_id,
        research_id=research_id,
        user_id=current_user_id,
    )
