"""Pydantic schemas for source management."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class SourceCreateRequest(BaseModel):
    """Request model for creating a new source."""

    research_id: str = Field(
        ...,
        description="ID of the research project this source belongs to",
    )
    title: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Source title",
    )
    url: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Source URL",
    )
    description: str | None = Field(
        None,
        max_length=2000,
        description="Source description",
    )
    author: str | None = Field(
        None,
        description="Source author",
    )
    published_date: datetime | None = Field(
        None,
        description="Source publication date",
    )
    content_type: str | None = Field(
        None,
        description="Content type (e.g., 'article', 'research_paper', 'news')",
    )
    relevance_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Relevance score (0.0 to 1.0)",
    )
    content: str | None = Field(
        None,
        description="Source content or excerpt",
    )
    metadata: dict[str, Any] | None = Field(
        None,
        description="Additional source metadata",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Climate Change Impact Study",
                "url": "https://example.com/study",
                "description": "A comprehensive study on climate change impacts",
                "author": "Dr. Jane Smith",
                "published_date": "2024-01-10T00:00:00Z",
                "content_type": "research_paper",
                "relevance_score": 0.95,
                "content": "Study findings show significant impacts...",
                "metadata": {"journal": "Nature Climate Change"},
            }
        }


class SourceUpdateRequest(BaseModel):
    """Request model for updating a source."""

    title: str | None = Field(
        None,
        min_length=1,
        max_length=500,
        description="Updated source title",
    )
    description: str | None = Field(
        None,
        max_length=2000,
        description="Updated source description",
    )
    author: str | None = Field(
        None,
        description="Updated source author",
    )
    published_date: datetime | None = Field(
        None,
        description="Updated publication date",
    )
    content_type: str | None = Field(
        None,
        description="Updated content type",
    )
    relevance_score: float | None = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Updated relevance score",
    )
    content: str | None = Field(
        None,
        description="Updated content or excerpt",
    )
    status: str | None = Field(
        None,
        description="Source status (e.g., 'pending', 'verified', 'rejected')",
    )
    metadata: dict[str, Any] | None = Field(
        None,
        description="Updated metadata",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Updated Study Title",
                "relevance_score": 0.92,
                "status": "verified",
            }
        }


class SourceResponse(BaseModel):
    """Response model for a source."""

    id: str = Field(..., description="Unique source identifier")
    research_id: str = Field(..., description="Research project ID")
    title: str = Field(..., description="Source title")
    url: str = Field(..., description="Source URL")
    description: str | None = Field(None, description="Source description")
    author: str | None = Field(None, description="Source author")
    published_date: datetime | None = Field(None, description="Publication date")
    content_type: str | None = Field(None, description="Content type")
    relevance_score: float = Field(..., description="Relevance score")
    content: str | None = Field(None, description="Source content or excerpt")
    status: str = Field(..., description="Source status")
    metadata: dict[str, Any] | None = Field(None, description="Additional metadata")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: str = Field(..., description="Creator user ID")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "source_001",
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Climate Change Impact Study",
                "url": "https://example.com/study",
                "description": "A comprehensive study on climate change impacts",
                "author": "Dr. Jane Smith",
                "published_date": "2024-01-10T00:00:00Z",
                "content_type": "research_paper",
                "relevance_score": 0.95,
                "content": "Study findings show significant impacts...",
                "status": "verified",
                "metadata": {"journal": "Nature Climate Change"},
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-15T10:30:00Z",
                "created_by": "user@example.com",
            }
        }


class SourceListResponse(BaseModel):
    """Response model for a list of sources."""

    items: list[SourceResponse] = Field(..., description="List of sources")
    total: int = Field(..., description="Total number of sources")
    page: int = Field(..., description="Current page")
    page_size: int = Field(..., description="Page size")
    has_more: bool = Field(..., description="Whether more pages exist")

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": "source_001",
                        "research_id": "550e8400-e29b-41d4-a716-446655440000",
                        "title": "Climate Change Impact Study",
                        "url": "https://example.com/study",
                        "description": "A comprehensive study on climate change impacts",
                        "author": "Dr. Jane Smith",
                        "published_date": "2024-01-10T00:00:00Z",
                        "content_type": "research_paper",
                        "relevance_score": 0.95,
                        "content": "Study findings show significant impacts...",
                        "status": "verified",
                        "metadata": {"journal": "Nature Climate Change"},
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


class SourceAnalysisResponse(BaseModel):
    """Response model for source analysis."""

    research_id: str = Field(..., description="Research project ID")
    total_sources: int = Field(..., description="Total number of sources")
    verified_sources: int = Field(..., description="Number of verified sources")
    pending_sources: int = Field(..., description="Number of pending sources")
    rejected_sources: int = Field(..., description="Number of rejected sources")
    average_relevance: float = Field(..., description="Average relevance score")
    content_types: dict[str, int] = Field(..., description="Source count by content type")
    sources_by_status: dict[str, int] = Field(..., description="Source count by status")

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "total_sources": 25,
                "verified_sources": 20,
                "pending_sources": 3,
                "rejected_sources": 2,
                "average_relevance": 0.85,
                "content_types": {"research_paper": 15, "article": 8, "news": 2},
                "sources_by_status": {"verified": 20, "pending": 3, "rejected": 2},
            }
        }
