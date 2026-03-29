from __future__ import annotations

from opensearchpy import OpenSearch

from app.core.config import AppConfig
from app.domain.search.dto import AutocompleteItem, AutocompleteQuery, AutocompleteResult
from app.infrastructure.opensearch.query_builder import AutocompleteQueryBuilder


class OpenSearchAutocompleteRepository:
    """OpenSearch 기반 자동완성 Repository."""

    def __init__(self, client: OpenSearch, config: AppConfig):
        self._client = client
        self._index = config.opensearch.index
        self._query_builder = AutocompleteQueryBuilder(
            config=config.search.autocomplete,
            index=self._index,
        )

    def search(self, query: AutocompleteQuery) -> AutocompleteResult:
        body = self._query_builder.build(query.query, query.max_results)
        response = self._client.search(index=self._index, body=body)

        hits = response.get("hits", {})
        total = hits.get("total", {}).get("value", 0)

        items: list[AutocompleteItem] = []
        for hit in hits.get("hits", []):
            source = hit.get("_source", {})
            highlight_fragments = hit.get("highlight", {}).get("name", [])
            highlight = highlight_fragments[0] if highlight_fragments else None

            items.append(
                AutocompleteItem(
                    name=source.get("name", ""),
                    category=source.get("category"),
                    brand=source.get("brand"),
                    score=hit.get("_score", 0.0),
                    highlight=highlight,
                )
            )

        return AutocompleteResult(items=items, total=total, query=query.query)
