from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, root_validator, validator


class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class AdminResponse(BaseModel):
    id: UUID
    username: str
    email: str | None
    first_name: str | None = None
    last_name: str | None = None
    created_at: datetime


class AdminProfileUpdateRequest(BaseModel):
    username: str | None = None
    email: EmailStr | None = None
    first_name: str | None = None
    last_name: str | None = None

    @root_validator(pre=True)
    def require_non_null_update(cls, values: dict[str, object]) -> dict[str, object]:
        if not values:
            raise ValueError("At least one profile field must be supplied.")
        for field in ("username", "email"):
            if field in values and values[field] is None:
                raise ValueError(f"{field} cannot be null.")
        return values

    @validator("username")
    def normalize_username(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized or len(normalized) > 100:
            raise ValueError("Username must contain between 1 and 100 characters.")
        return normalized

    @validator("email")
    def normalize_email(cls, value: EmailStr | None) -> str | None:
        if value is None:
            return None
        normalized = str(value).strip().casefold()
        if len(normalized) > 320:
            raise ValueError("Email must contain at most 320 characters.")
        return normalized

    @validator("first_name", "last_name")
    def normalize_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        if len(normalized) > 100:
            raise ValueError("Name must contain at most 100 characters.")
        return normalized

    class Config:
        extra = "forbid"


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str
    new_password_confirmation: str

    @validator("current_password")
    def validate_current_password(cls, value: str) -> str:
        if not value or len(value) > 1024:
            raise ValueError("Current password must contain between 1 and 1024 characters.")
        return value

    @validator("new_password", "new_password_confirmation")
    def validate_new_password(cls, value: str) -> str:
        if len(value) < 12:
            raise ValueError("Password must contain at least 12 characters.")
        if len(value) > 1024:
            raise ValueError("Password must contain at most 1024 characters.")
        return value

    @root_validator
    def passwords_match(cls, values: dict[str, str]) -> dict[str, str]:
        password = values.get("new_password")
        confirmation = values.get("new_password_confirmation")
        if password is not None and confirmation is not None and password != confirmation:
            raise ValueError("New password confirmation does not match.")
        return values

    class Config:
        extra = "forbid"
