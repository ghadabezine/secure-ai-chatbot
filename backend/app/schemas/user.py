from pydantic import BaseModel, Field, field_validator

from app.models.classification import CLASSIFICATION_LEVELS
from app.utils.password_utils import validate_password, validate_username


class UserBase(BaseModel):
    role: str = Field(default="employee", pattern="^(employee|manager|admin)$")
    clearance_level: str = Field(default="internal")
    can_ask_sensitive: bool = False

    @field_validator("clearance_level")
    @classmethod
    def validate_clearance(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized not in CLASSIFICATION_LEVELS:
            raise ValueError(
                f"clearance_level must be one of: {', '.join(CLASSIFICATION_LEVELS)}"
            )
        return normalized


class UserCreateRequest(UserBase):
    username: str = Field(..., min_length=3, max_length=32)
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        return validate_username(value)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        return validate_password(value)


class UserUpdateRequest(BaseModel):
    role: str | None = Field(default=None, pattern="^(employee|manager|admin)$")
    clearance_level: str | None = None
    can_ask_sensitive: bool | None = None
    is_active: bool | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)

    @field_validator("clearance_level")
    @classmethod
    def validate_clearance(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().lower()
        if normalized not in CLASSIFICATION_LEVELS:
            raise ValueError(
                f"clearance_level must be one of: {', '.join(CLASSIFICATION_LEVELS)}"
            )
        return normalized

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return validate_password(value)


class UserResponse(BaseModel):
    username: str
    role: str
    clearance_level: str
    can_ask_sensitive: bool
    is_active: bool


class UserListResponse(BaseModel):
    users: list[UserResponse]
    total: int


class UserCapabilities(BaseModel):
    can_chat: bool
    can_upload_documents: bool
    can_delete_documents: bool
    can_view_dashboard: bool
    can_manage_users: bool
    can_ask_sensitive: bool
    clearance_level: str


class MeResponse(BaseModel):
    username: str
    role: str
    clearance_level: str
    can_ask_sensitive: bool
    is_active: bool
    capabilities: UserCapabilities


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def check_new_password(cls, value: str) -> str:
        return validate_password(value)
