"""Research findings API endpoints.

This module provides endpoints for retrieving and managing research findings,
including search results, extracted information, and analysis summaries.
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
from .deps import CurrentToken, CurrentUserID, RequestID

logger = get_logger("app.api.v1.findings")
router = APIRouter()

settings = get_settings()


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class FindingCreateRequest(BaseModel):
    """Request model for creating a new research finding."""

    research_id: str = Field(..., description="ID of the research project")
    title: str = Field(..., min_length=1, max_length=500, description="Finding title")
    description: str = Field(..., min_length=1, max_length=5000, description="Finding description")
    source_url: str | None = Field(None, description="URL of the source")
    source_title: str | None = Field(None, description="Title of the source")
    relevance_score: float = Field(
        ..., ge=0.0, le=1.0, description="Relevance score (0.0 to 1.0)"
    )
    confidence_score: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)"
    )
    tags: list[str] | None = Field(None, description="Tags for categorization")
    metadata: dict[str, Any] | None = Field(None, description="Additional metadata")

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Climate change increases flood risk",
                "description": "Recent studies show a 40% increase in flood frequency...",
                "source_url": "https://example.com/study",
                "source_title": "Flood Risk Study 2024",
                "relevance_score": 0.85,
                "confidence_score": 0.92,
                "tags": ["climate", "floods", "risk"],
            }
        }


class FindingUpdateRequest(BaseModel):
    """Request model for updating a finding."""

    title: str | None = Field(None, min_length=1, max_length=500)
    description: str | None = Field(None, min_length=1, max_length=5000)
    relevance_score: float | None = Field(None, ge=0.0, le=1.0)
    confidence_score: float | None = Field(None, ge=0.0, le=1.0)
    status: str | None = Field(
        None,
        description="Finding status (e.g., 'pending', 'verified', 'disputed', 'rejected')",
    )
    tags: list[str] | None = Field(None)
    metadata: dict[str, Any] | None = Field(None)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Updated finding title",
                "confidence_score": 0.88,
                "status": "verified",
            }
        }


class FindingResponse(BaseModel):
    """Response model for a research finding."""

    id: str = Field(..., description="Unique finding identifier")
    research_id: str = Field(..., description="Research project ID")
    title: str = Field(..., description="Finding title")
    description: str = Field(..., description="Finding description")
    source_url: str | None = Field(None, description="Source URL")
    source_title: str | None = Field(None, description="Source title")
    relevance_score: float = Field(..., description="Relevance score")
    confidence_score: float = Field(..., description="Confidence score")
    status: str = Field(..., description="Finding status")
    tags: list[str] = Field(default_factory=list, description="Tags")
    metadata: dict[str, Any] | None = Field(None, description="Additional metadata")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: str = Field(..., description="Creator user ID")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "finding_001",
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Climate change increases flood risk",
                "description": "Recent studies show a 40% increase in flood frequency...",
                "source_url": "https://example.com/study",
                "source_title": "Flood Risk Study 2024",
                "relevance_score": 0.85,
                "confidence_score": 0.92,
                "status": "verified",
                "tags": ["climate", "floods", "risk"],
                "metadata": {"study_date": "2024-01-10"},
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-15T10:30:00Z",
                "created_by": "user@example.com",
            }
        }


class FindingListResponse(BaseModel):
    """Response model for a list of findings."""

    items: list[FindingResponse] = Field(..., description="List of findings")
    total: int = Field(..., description="Total number of findings")
    page: int = Field(..., description="Current page")
    page_size: int = Field(..., description="Page size")
    has_more: bool = Field(..., description="Whether more pages exist")

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": "finding_001",
                        "research_id": "550e8400-e29b-41d4-a716-446655440000",
                        "title": "Climate change increases flood risk",
                        "description": "Recent studies show a 40% increase in flood frequency...",
                        "source_url": "https://example.com/study",
                        "source_title": "Flood Risk Study 2024",
                        "relevance_score": 0.85,
                        "confidence_score": 0.92,
                        "status": "verified",
                        "tags": ["climate", "floods", "risk"],
                        "metadata": None,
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


class FindingAnalysisResponse(BaseModel):
    """Response model for finding analysis summary."""

    research_id: str = Field(..., description="Research project ID")
    total_findings: int = Field(..., description="Total number of findings")
    verified_findings: int = Field(..., description="Number of verified findings")
    disputed_findings: int = Field(..., description="Number of disputed findings")
    pending_findings: int = Field(..., description="Number of pending findings")
    average_relevance: float = Field(..., description="Average relevance score")
    average_confidence: float = Field(..., description="Average confidence score")
    top_tags: list[str] = Field(..., description="Most common tags")
    findings_by_status: dict[str, int] = Field(..., description="Findings grouped by status")

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "total_findings": 15,
                "verified_findings": 12,
                "disputed_findings": 2,
                "pending_findings": 1,
                "average_relevance": 0.78,
                "average_confidence": 0.85,
                "top_tags": ["climate", "environment", "policy"],
                "findings_by_status": {"verified": 12, "disputed": 2, "pending": 1},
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
                "error": "Finding not found",
                "code": "FINDING_NOT_FOUND",
                "details": {"finding_id": "invalid-id"},
            }
        }


# ---------------------------------------------------------------------------
# In-memory storage (demo only; replace with database in production)
# ---------------------------------------------------------------------------

findings_store: dict[str, dict[str, Any]] = {}
finding_counter: int = 0


def _generate_finding_id() -> str:
    global finding_counter
    finding_counter += 1
    return f"finding_{finding_counter:06d}"


def _validate_status(status: str) -> str:
    valid_statuses = {"pending", "verified", "disputed", "rejected"}
    if status.lower() not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid status: {status}. Must be one of {valid_statuses}",
        )
    return status.lower()


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.post(
    "/",
    response_model=FindingResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {"description": "Finding created"},
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
async def create_finding(
    request: Request,
    finding_data: FindingCreateRequest,
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> FindingResponse:
    """Create a new research finding."""
    now = datetime.now(timezone.utc)

    finding = {
        "id": _generate_finding_id(),
        "research_id": finding_data.research_id,
        "title": finding_data.title,
        "description": finding_data.description,
        "source_url": finding_data.source_url,
        "source_title": finding_data.source_title,
        "relevance_score": finding_data.relevance_score,
        "confidence_score": finding_data.confidence_score,
        "status": "pending",
        "tags": finding_data.tags or [],
        "metadata": finding_data.metadata,
        "created_at": now,
        "updated_at": now,
        "created_by": current_user_id,
    }

    findings_store[finding["id"]] = finding

    logger.info(
        "Finding created",
        request_id=request_id,
        finding_id=finding["id"],
        research_id=finding_data.research_id,
        user_id=current_user_id,
    )

    return FindingResponse(**finding)


@router.get(
    "/",
    response_model=FindingListResponse,
    responses={
        200: {"description": "List of findings"},
        401: {"model": ErrorResponse},
    },
)
async def list_findings(
    request: Request,
    research_id: str | None = Query(None, description="Filter by research ID"),
    status: str | None = Query(None, description="Filter by status"),
    search: str | None = Query(None, description="Search in title and description"),
    tags: list[str] | None = Query(None, description="Filter by tags (comma-separated)"),
    min_relevance: float | None = Query(None, ge=0.0, le=1.0, description="Minimum relevance score"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> FindingListResponse:
    """List research findings."""
    user_findings = [
        f for f in findings_store.values() if f["created_by"] == current_user_id
    ]

    if research_id:
        user_findings = [f for f in user_findings if f["research_id"] == research_id]

    if status:
        user_findings = [f for f in user_findings if f["status"] == status.lower()]

    if search:
        s = search.lower()
        user_findings = [
            f
            for f in user_findings
            if s in f["title"].lower() or s in f["description"].lower()
        ]

    if tags:
        tag_list = [t.strip() for t in tags[0].split(",") if t.strip()]
        user_findings = [
            f for f in user_findings if any(t in f["tags"] for t in tag_list)
        ]

    if min_relevance is not None:
        user_findings = [f for f in user_findings if f["relevance_score"] >= min_relevance]

    user_findings.sort(key=lambda x: x["created_at"], reverse=True)

    total = len(user_findings)
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    paginated = user_findings[start_idx:end_idx]

    return FindingListResponse(
        items=[FindingResponse(**f) for f in paginated],
        total=total,
        page=page,
        page_size=page_size,
        has_more=end_idx < total,
    )


@router.get(
    "/analysis/{research_id}",
    response_model=FindingAnalysisResponse,
    responses={
        200: {"description": "Finding analysis summary"},
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
async def get_finding_analysis(
    request: Request,
    research_id: str,
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> FindingAnalysisResponse:
    """Get analysis summary for findings in a research project."""
    user_findings = [
        f
        for f in findings_store.values()
        if f["created_by"] == current_user_id and f["research_id"] == research_id
    ]

    if not user_findings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No findings found for research: {research_id}",
        )

    total = len(user_findings)
    verified = sum(1 for f in user_findings if f["status"] == "verified")
    disputed = sum(1 for f in user_findings if f["status"] == "disputed")
    pending = sum(1 for f in user_findings if f["status"] == "pending")

    avg_relevance = sum(f["relevance_score"] for f in user_findings) / total if total else 0
    avg_confidence = sum(f["confidence_score"] for f in user_findings) / total if total else 0

    tag_counts: dict[str, int] = {}
    for f in user_findings:
        for tag in f["tags"]:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    top_tags = sorted(tag_counts.keys(), key=lambda t: tag_counts[t], reverse=True)[:5]

    by_status: dict[str, int] = {}
    for f in user_findings:
        by_status[f["status"]] = by_status.get(f["status"], 0) + 1

    logger.info(
        "Finding analysis retrieved",
        request_id=request_id,
        research_id=research_id,
        user_id=current_user_id,
    )

    return FindingAnalysisResponse(
        research_id=research_id,
        total_findings=total,
        verified_findings=verified,
        disputed_findings=disputed,
        pending_findings=pending,
        average_relevance=round(avg_relevance, 2),
        average_confidence=round(avg_confidence, 2),
        top_tags=top_tags,
        findings_by_status=by_status,
    )


@router.get(
    "/{finding_id}",
    response_model=FindingResponse,
    responses={
        200: {"description": "Finding details"},
        404: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
    },
)
async def get_finding(
    request: Request,
    finding_id: str,
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> FindingResponse:
    """Get a specific finding by ID."""
    if not finding_id.startswith("finding_"):
        raise HTTPException(status_code=400, detail="Invalid finding ID format")

    finding = findings_store.get(finding_id)
    if not finding:
        raise HTTPException(status_code=404, detail=f"Finding not found: {finding_id}")

    if finding["created_by"] != current_user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    logger.info(
        "Finding retrieved",
        request_id=request_id,
        finding_id=finding_id,
        user_id=current_user_id,
    )

    return FindingResponse(**finding)


@router.patch(
    "/{finding_id}",
    response_model=FindingResponse,
    responses={
        200: {"description": "Finding updated"},
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
    },
)
async def update_finding(
    request: Request,
    finding_id: str,
    update_data: FindingUpdateRequest,
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> FindingResponse:
    """Update a research finding."""
    if not finding_id.startswith("finding_"):
        raise HTTPException(status_code=400, detail="Invalid finding ID format")

    finding = findings_store.get(finding_id)
    if not finding:
        raise HTTPException(status_code=404, detail=f"Finding not found: {finding_id}")

    if finding["created_by"] != current_user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    update_dict = update_data.model_dump(exclude_unset=True)
    if "status" in update_dict:
        update_dict["status"] = _validate_status(update_dict["status"])

    for key, value in update_dict.items():
        if key not in ("created_by", "created_at", "research_id"):
            finding[key] = value

    finding["updated_at"] = datetime.now(timezone.utc)

    logger.info(
        "Finding updated",
        request_id=request_id,
        finding_id=finding_id,
        user_id=current_user_id,
        fields=list(update_dict.keys()),
    )

    return FindingResponse(**finding)


@router.delete(
    "/{finding_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        204: {"description": "Finding deleted"},
        404: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
    },
)
async def delete_finding(
    request: Request,
    finding_id: str,
    current_user_id: CurrentUserID,
    request_id: RequestID,
) -> None:
    """Delete a research finding."""
    if not finding_id.startswith("finding_"):
        raise HTTPException(status_code=400, detail="Invalid finding ID format")

    finding = findings_store.get(finding_id)
    if not finding:
        raise HTTPException(status_code=404, detail=f"Finding not found: {finding_id}")

    if finding["created_by"] != current_user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    del findings_store[finding_id]

    logger.info(
        "Finding deleted",
        request_id=request_id,
        finding_id=finding_id,
        user_id=current_user_id,
    )
