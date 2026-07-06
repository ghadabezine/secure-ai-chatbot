from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.permissions import require_admin
from app.schemas.user import (
    UserCreateRequest,
    UserListResponse,
    UserResponse,
    UserUpdateRequest,
)
from app.services.user_service import create_user, list_users, update_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=UserListResponse)
def get_users(_admin: dict = Depends(require_admin)):
    users = list_users(include_inactive=True)
    return UserListResponse(
        users=[UserResponse(**user) for user in users],
        total=len(users),
    )


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user_account(body: UserCreateRequest, _admin: dict = Depends(require_admin)):
    try:
        user = create_user(
            username=body.username,
            password=body.password,
            role=body.role,
            clearance_level=body.clearance_level,
            can_ask_sensitive=body.can_ask_sensitive,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return UserResponse(**user)


@router.patch("/{username}", response_model=UserResponse)
def update_user_account(
    username: str,
    body: UserUpdateRequest,
    admin: dict = Depends(require_admin),
):
    try:
        user = update_user(
            username,
            role=body.role,
            clearance_level=body.clearance_level,
            can_ask_sensitive=body.can_ask_sensitive,
            is_active=body.is_active,
            password=body.password,
            actor_username=admin.get("username"),
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return UserResponse(**user)
