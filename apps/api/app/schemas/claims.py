"""Pydantic schemas for claim management."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class ClaimCreateRequest(BaseModel):
    """Request model for creating a new claim."""

    research_id: str = Field(
        ...,
        description="ID of the research project this claim belongs to",
    )
    content: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Claim content",
    )
    source_id: str | None = Field(
        None,
        description="ID of the source this claim is based on",
    )
    claim_type: str = Field(
        ...,
        description="Type of claim (e.g., 'factual', 'statistical', 'qualitative')",
    )
    confidence_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence score (0.0 to 1.0)",
    )
    supporting_evidence: list[str] | None = Field(
        None,
        description="List of supporting evidence IDs or references",
    )
    contradicting_evidence: list[str] | None = Field(
        None,
        description="List of contradicting evidence IDs or references",
    )
    notes: str | None = Field(
        None,
        max_length=2000,
        description="Additional notes about the claim",
    )
    metadata: dict[str, Any] | None = Field(
        None,
        description="Additional claim metadata",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "content": "Global temperatures have risen by 1.1°C since pre-industrial times",
                "source_id": "source_001",
                "claim_type": "statistical",
                "confidence_score": 0.95,
                "supporting_evidence": ["evidence_001", "evidence_002"],
                "contradicting_evidence": [],
                "notes": "Based on IPCC AR6 report",
                "metadata": {"dataset": "NASA GISS"},
            }
        }


class ClaimUpdateRequest(BaseModel):
    """Request model for updating a claim."""

    content: str | None = Field(
        None,
        min_length=1,
        max_length=5000,
        description="Updated claim content",
    )
    source_id: str | None = Field(
        None,
        description="Updated source ID",
    )
    claim_type: str | None = Field(
        None,
        description="Updated claim type",
    )
    confidence_score: float | None = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Updated confidence score",
    )
    status: str | None = Field(
        None,
        description="Claim status (e.g., 'pending', 'verified', 'disputed', 'rejected')",
    )
    supporting_evidence: list[str] | None = Field(
        None,
        description="Updated supporting evidence",
    )
    contradicting_evidence: list[str] | None = Field(
        None,
        description="Updated contradicting evidence",
    )
    notes: str | None = Field(
        None,
        max_length=2000,
        description="Updated notes",
    )
    metadata: dict[str, Any] | None = Field(
        None,
        description="Updated metadata",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "content": "Global temperatures have risen by 1.2°C since pre-industrial times",
                "confidence_score": 0.93,
                "status": "verified",
            }
        }


class ClaimResponse(BaseModel):
    """Response model for a claim."""

    id: str = Field(..., description="Unique claim identifier")
    research_id: str = Field(..., description="Research project ID")
    content: str = Field(..., description="Claim content")
    source_id: str | None = Field(None, description="Source ID")
    claim_type: str = Field(..., description="Claim type")
    confidence_score: float = Field(..., description="Confidence score")
    status: str = Field(..., description="Claim status")
    supporting_evidence: list[str] = Field(default_factory=list, description="Supporting evidence")
    contradicting_evidence: list[str] = Field(default_factory=list, description="Contradicting evidence")
    notes: str | None = Field(None, description="Notes")
    metadata: dict[str, Any] | None = Field(None, description="Additional metadata")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: str = Field(..., description="Creator user ID")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "claim_001",
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "content": "Global temperatures have risen by 1.1°C since pre-industrial times",
                "source_id": "source_001",
                "claim_type": "statistical",
                "confidence_score": 0.95,
                "status": "verified",
                "supporting_evidence": ["evidence_001", "evidence_002"],
                "contradicting_evidence": [],
                "notes": "Based on IPCC AR6 report",
                "metadata": {"dataset": "NASA GISS"},
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-15T10:30:00Z",
                "created_by": "user@example.com",
            }
        }


class ClaimListResponse(BaseModel):
    """Response model for a list of claims."""

    items: list[ClaimResponse] = Field(..., description="List of claims")
    total: int = Field(..., description="Total number of claims")
    page: int = Field(..., description="Current page")
    page_size: int = Field(..., description="Page size")
    has_more: bool = Field(..., description="Whether more pages exist")

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": "claim_001",
                        "research_id": "550e8400-e29b-41d4-a716-446655440000",
                        "content": "Global temperatures have risen by 1.1°C since pre-industrial times",
                        "source_id": "source_001",
                        "claim_type": "statistical",
                        "confidence_score": 0.95,
                        "status": "verified",
                        "supporting_evidence": ["evidence_001", "evidence_002"],
                        "contradicting_evidence": [],
                        "notes": "Based on IPCC AR6 report",
                        "metadata": {"dataset": "NASA GISS"},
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


class ClaimAnalysisResponse(BaseModel):
    """Response model for claim analysis."""

    research_id: str = Field(..., description="Research project ID")
    total_claims: int = Field(..., description="Total number of claims")
    verified_claims: int = Field(..., description="Number of verified claims")
    disputed_claims: int = Field(..., description="Number of disputed claims")
    pending_claims: int = Field(..., description="Number of pending claims")
    rejected_claims: int = Field(..., description="Number of rejected claims")
    average_confidence: float = Field(..., description="Average confidence score")
    claim_types: dict[str, int] = Field(..., description="Claim count by type")
    claims_by_status: dict[str, int] = Field(..., description="Claim count by status")

    class Config:
        json_schema_extra = {
            "example": {
                "research_id": "550e8400-e29b-41d4-a716-446655440000",
                "total_claims": 30,
                "verified_claims": 25,
                "disputed_claims": 3,
                "pending_claims": 2,
                "rejected_claims": 0,
                "average_confidence": 0.88,
                "claim_types": {"factual": 20, "statistical": 8, "qualitative": 2},
                "claims_by_status": {"verified": 25, "disputed": 3, "pending": 2},
            }
        }
