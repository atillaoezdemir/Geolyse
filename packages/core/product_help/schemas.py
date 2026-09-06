from __future__ import annotations

from datetime import date
from enum import Enum

from pydantic import BaseModel, Field, validator


class HelpVisibility(str, Enum):
    PUBLIC = "public"
    AUTHENTICATED = "authenticated"
    ADMIN = "admin"


class HelpArticleMetadata(BaseModel):
    id: str = Field(regex=r"^[a-z0-9-]+$")
    version: int = Field(default=1, ge=1)
    title: str = Field(min_length=3, max_length=100)
    locale: str = Field(regex=r"^[a-z]{2}$")
    visibility: HelpVisibility
    contexts: list[str] = Field(min_items=1, max_items=4)
    intents: list[str] = Field(min_items=3, max_items=5)
    keywords: list[str] = Field(min_items=4, max_items=8)
    suggested_prompts: list[str] = Field(min_items=2, max_items=3)
    actions: list[str] = Field(default_factory=list)
    related_articles: list[str] = Field(min_items=2, max_items=3)
    last_reviewed: date

    @validator("intents", "keywords", "contexts", "actions", "related_articles", each_item=True)
    def non_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("list values must not be blank")
        return value


class HelpArticle(BaseModel):
    metadata: HelpArticleMetadata
    body: str = Field(min_length=1)
    path: str

    @property
    def id(self) -> str:
        return self.metadata.id

