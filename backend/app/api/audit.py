from fastapi import APIRouter, Depends, HTTPException

from app.dependencies.permissions import require_dashboard_access
from app.schemas.audit import AuditSummaryResponse
from app.services.audit_summary_service import build_audit_summary

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/summary", response_model=AuditSummaryResponse)
def audit_summary(_user: dict = Depends(require_dashboard_access)):
    data = build_audit_summary()
    return AuditSummaryResponse(**data)