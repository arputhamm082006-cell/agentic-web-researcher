"""Pydantic schemas for research operations."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class ResearchCreateRequest(BaseModel):
    """Request model for creating a new research project."""

    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Research title",
    )
    description: str | None = Field(
        None,
        max_length=2000,
        description="Optional research description",
    )
    query: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Research query or topic",
    )
    parameters: dict[str, Any] | None = Field(
        None,
        description="Optional research parameters or configuration",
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
        None,
        min_length=1,
        max_length=200,
        description="Updated research title",
    )
    description: str | None = Field(
        None,
        max_length=2000,
        description="Updated research description",
    )
    status: str | None = Field(
        None,
        description="Updated research status (e.g., 'pending', 'in_progress', 'completed', 'cancelled')",
    )
    parameters: dict[str, Any] | None = Field(
        None,
        description="Updated research parameters",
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


class ResearchProgress(BaseModel):
    """Model for research progress updates."""

    research_id: str = Field(..., description="Research ID")
    progress_percentage: float = Field(
        ..., ge=0.0, le=100.0, description="Progress percentage (0-100)"
    )
    current_step: str = Field(..., description="Current processing step")
    message: str = Field(..., description="Progress message")
    details: dict[str, Any] | None = Field(None, description="Additional progress details")

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "progress_percentage": 45.5,
                "current_step": "analyzing_sources",
                "message": "Analyzing 45 sources",
                "details": {"sources_processed": 45, "total_sources": 100},
            }
        }


class ResearchStatusUpdate(BaseModel):
    """Model for research status updates."""

    research_id: str = Field(..., description="Research ID")
    status: str = Field(..., description="New status")
    message: str | None = Field(None, description="Status message")
    progress_percentage: float | None = Field(
        None, ge=0.0, le=100.0, description="Updated progress percentage"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "completed",
                "message": "Research completed successfully",
                "progress_percentage": 100.0,
            }
        }
