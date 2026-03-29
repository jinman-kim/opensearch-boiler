from __future__ import annotations

from pydantic import BaseModel


class AutocompleteQuery(BaseModel):
    query: str
    max_results: int = 10


class AutocompleteItem(BaseModel):
    name: str
    category: str | None = None
    brand: str | None = None
    score: float = 0.0
    highlight: str | None = None


class AutocompleteResult(BaseModel):
    items: list[AutocompleteItem]
    total: int = 0
    query: str = ""
