"""Pydantic schemas for report generation."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class ReportCreateRequest(BaseModel):
    """Request model for generating a new report."""

    research_id: str = Field(
        ...,
        description="ID of the research project to generate a report for",
    )
    format: str = Field(
        ...,
        description="Report format (e.g., 'markdown', 'html', 'pdf')",
    )
    title: str | None = Field(
        None,
        min_length=1,
        max_length=200,
        description="Custom report title (uses research title if not provided)",
    )
    include_sources: bool = Field(
        True,
        description="Whether to include source references",
    )
    include_timeline: bool = Field(
        True,
        description="Whether to include research timeline",
    )
    include_findings: bool = Field(
        True,
        description="Whether to include detailed findings",
    )
    include_analysis: bool = Field(
        True,
        description="Whether to include analysis and insights",
    )
    options: dict[str, Any] | None = Field(
        None,
        description="Additional report options or configuration",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "format": "markdown",
                "title": "Climate Change Impact Report",
                "include_sources": True,
                "include_timeline": True,
                "include_findings": True,
                "include_analysis": True,
                "options": {"depth": "comprehensive", "tone": "academic"},
            }
        }


class ReportUpdateRequest(BaseModel):
    """Request model for updating a report."""

    title: str | None = Field(
        None,
        min_length=1,
        max_length=200,
        description="Updated report title",
    )
    status: str | None = Field(
        None,
        description="Report status (e.g., 'draft', 'review', 'final')",
    )
    content: str | None = Field(
        None,
        description="Updated report content",
    )
    options: dict[str, Any] | None = Field(
        None,
        description="Updated report options",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Updated Report Title",
                "status": "review",
            }
        }


class ReportResponse(BaseModel):
    """Response model for a report."""

    id: str = Field(..., description="Unique report identifier")
    research_id: str = Field(..., description="Research project ID")
    title: str = Field(..., description="Report title")
    format: str = Field(..., description="Report format")
    status: str = Field(..., description="Report status")
    content: str | None = Field(None, description="Report content")
    content_length: int | None = Field(None, description="Content length in characters")
    word_count: int | None = Field(None, description="Word count")
    source_count: int | None = Field(None, description="Number of sources cited")
    finding_count: int | None = Field(None, description="Number of findings included")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    generated_at: datetime | None = Field(None, description="Generation timestamp")
    created_by: str = Field(..., description="Creator user ID")
    metadata: dict[str, Any] | None = Field(None, description="Additional metadata")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "report_001",
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Climate Change Impact Report",
                "format": "markdown",
                "status": "completed",
                "content": "# Climate Change Impact Report\n\n## Executive Summary...",
                "content_length": 15000,
                "word_count": 2500,
                "source_count": 25,
                "finding_count": 15,
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-15T12:00:00Z",
                "generated_at": "2024-01-15T11:30:00Z",
                "created_by": "user@example.com",
                "metadata": {"generation_time_seconds": 3600},
            }
        }


class ReportListResponse(BaseModel):
    """Response model for a list of reports."""

    items: list[ReportResponse] = Field(..., description="List of reports")
    total: int = Field(..., description="Total number of reports")
    page: int = Field(..., description="Current page")
    page_size: int = Field(..., description="Page size")
    has_more: bool = Field(..., description="Whether more pages exist")

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": "report_001",
                        "research_id": "550e8400-e29b-41d4-a716-446655440000",
                        "title": "Climate Change Impact Report",
                        "format": "markdown",
                        "status": "completed",
                        "content": None,
                        "content_length": 15000,
                        "word_count": 2500,
                        "source_count": 25,
                        "finding_count": 15,
                        "created_at": "2024-01-15T10:30:00Z",
                        "updated_at": "2024-01-15T12:00:00Z",
                        "generated_at": "2024-01-15T11:30:00Z",
                        "created_by": "user@example.com",
                        "metadata": None,
                    }
                ],
                "total": 1,
                "page": 1,
                "page_size": 20,
                "has_more": False,
            }
        }


class ReportContentResponse(BaseModel):
    """Response model for report content."""

    id: str = Field(..., description="Report ID")
    title: str = Field(..., description="Report title")
    format: str = Field(..., description="Report format")
    content: str = Field(..., description="Full report content")
    content_type: str = Field(..., description="Content type (e.g., 'text/markdown', 'text/html')")
    download_url: str | None = Field(None, description="URL for downloading the report")
    generated_at: datetime = Field(..., description="Generation timestamp")
    metadata: dict[str, Any] | None = Field(None, description="Additional metadata")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "report_001",
                "title": "Climate Change Impact Report",
                "format": "markdown",
                "content": "# Climate Change Impact Report\n\n## Executive Summary...",
                "content_type": "text/markdown",
                "download_url": "/api/v1/reports/report_001/download",
                "generated_at": "2024-01-15T11:30:00Z",
                "metadata": {"word_count": 2500, "source_count": 25},
            }
        }


class ReportAnalysisResponse(BaseModel):
    """Response model for report analysis."""

    research_id: str = Field(..., description="Research project ID")
    total_reports: int = Field(..., description="Total number of reports")
    completed_reports: int = Field(..., description="Number of completed reports")
    draft_reports: int = Field(..., description="Number of draft reports")
    average_word_count: float = Field(..., description="Average word count")
    average_sources: float = Field(..., description="Average number of sources")
    report_formats: dict[str, int] = Field(..., description="Report count by format")
    reports_by_status: dict[str, int] = Field(..., description="Report count by status")

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "total_reports": 5,
                "completed_reports": 3,
                "draft_reports": 2,
                "average_word_count": 2450.0,
                "average_sources": 22.4,
                "report_formats": {"markdown": 3, "html": 1, "pdf": 1},
                "reports_by_status": {"completed": 3, "draft": 2},
            }
        }
