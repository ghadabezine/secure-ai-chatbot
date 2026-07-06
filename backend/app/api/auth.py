from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth import get_current_user
from app.permissions import get_user_capabilities
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import ChangePasswordRequest, MeResponse, UserCapabilities
from app.services.auth_service import authenticate_user, create_access_token
from app.services.user_service import change_password, get_user_session_by_username

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest):
    user = authenticate_user(request.username, request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    access_token = create_access_token(
        data={
            "sub": user["username"],
            "role": user["role"],
            "clearance_level": user["clearance_level"],
        }
    )

    return TokenResponse(
        access_token=access_token,
        role=user["role"],
        username=user["username"],
        clearance_level=user["clearance_level"],
        can_ask_sensitive=user["can_ask_sensitive"],
    )


@router.get("/me", response_model=MeResponse)
def get_me(current_user: dict = Depends(get_current_user)):
    return MeResponse(
        **current_user,
        capabilities=UserCapabilities(**get_user_capabilities(current_user)),
    )


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_my_password(
    body: ChangePasswordRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        change_password(
            current_user["username"],
            body.current_password,
            body.new_password,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return None
