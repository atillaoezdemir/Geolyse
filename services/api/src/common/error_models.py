from pydantic import BaseModel, Field


class ErrorResponseDto(BaseModel):
    detail: str = Field(
        examples=["Project not found"],
    )