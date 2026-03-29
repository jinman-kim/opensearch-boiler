from __future__ import annotations

from pydantic import BaseModel, Field


class AutocompleteRequest(BaseModel):
    query: str = Field(..., min_length=1, description="검색어")
    size: int | None = Field(None, ge=1, le=50, description="결과 수")


class AutocompleteItemResponse(BaseModel):
    name: str
    category: str | None = None
    brand: str | None = None
    score: float = 0.0
    highlight: str | None = None


class AutocompleteResponse(BaseModel):
    query: str
    total: int
    items: list[AutocompleteItemResponse]
