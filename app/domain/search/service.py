from __future__ import annotations

from app.domain.search.dto import AutocompleteQuery, AutocompleteResult
from app.infrastructure.opensearch.repository import OpenSearchAutocompleteRepository


class SearchService:
    """검색 서비스 레이어 — 추후 neo4j, hybrid 모드 확장 가능."""

    def __init__(self, repository: OpenSearchAutocompleteRepository):
        self._repository = repository

    def autocomplete(self, query: str, max_results: int) -> AutocompleteResult:
        dto = AutocompleteQuery(query=query, max_results=max_results)
        return self._repository.search(dto)
