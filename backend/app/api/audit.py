from fastapi import APIRouter, Depends, HTTPException

from app.dependencies.auth import get_current_user
from app.schemas.audit import AuditSummaryResponse
from app.services.audit_summary_service import build_audit_summary

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/summary", response_model=AuditSummaryResponse)
def audit_summary(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "manager":
        raise HTTPException(
            status_code=403,
            detail="Manager access only.",
        )

    data = build_audit_summary()
    return AuditSummaryResponse(**data)