from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, EmailStr, validator


class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class AdminResponse(BaseModel):
    id: UUID
    username: str
    email: str | None


class AdminProfileUpdateRequest(BaseModel):
    email: EmailStr

    @validator("email")
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().casefold()
