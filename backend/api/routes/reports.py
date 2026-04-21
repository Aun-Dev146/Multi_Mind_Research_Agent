"""Reports API routes — GET /reports, GET /reports/{id}."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from db.models import ReportSummary, ReportDetail
from db.supabase_client import get_report, list_reports

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/", response_model=list[ReportSummary])
async def get_reports(limit: int = 20, offset: int = 0):
    """List recent reports."""
    reports = await list_reports(limit=limit, offset=offset)
    return reports


@router.get("/{report_id}", response_model=ReportDetail)
async def get_report_by_id(report_id: str):
    """Fetch a single report by ID."""
    report = await get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
