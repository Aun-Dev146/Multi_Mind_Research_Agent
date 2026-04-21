"""Pydantic models for API request/response validation."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    query: str = Field(..., min_length=5, max_length=2000, description="Research question")
    depth: str = Field(default="quick", pattern="^(quick|detailed)$")
    output_format: str = Field(default="pdf", pattern="^(pdf|markdown)$")
    domain_constraints: list[str] = Field(default_factory=list)


class ResearchResponse(BaseModel):
    report_id: str
    status: str
    message: str


class ReportSummary(BaseModel):
    id: str
    query: str
    created_at: str
    metadata: dict = Field(default_factory=dict)


class ReportDetail(BaseModel):
    id: str
    query: str
    report: str
    sources: list[dict] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)
    created_at: str
