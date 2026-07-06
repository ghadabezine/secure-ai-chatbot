from fastapi import Depends, HTTPException, status

from app.dependencies.auth import get_current_user
from app.permissions import can_manage_users, can_view_dashboard


def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    if not can_manage_users(current_user.get("role", "")):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )
    return current_user


def require_dashboard_access(current_user: dict = Depends(get_current_user)) -> dict:
    if not can_view_dashboard(current_user.get("role", "")):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Manager or administrator access required.",
        )
    return current_user
