from __future__ import annotations

import functools

from opensearchpy import OpenSearch

from app.core.config import AppConfig, load_config
from app.domain.search.service import SearchService
from app.infrastructure.opensearch.client import create_opensearch_client
from app.infrastructure.opensearch.repository import OpenSearchAutocompleteRepository


@functools.lru_cache(maxsize=1)
def get_config() -> AppConfig:
    return load_config()


@functools.lru_cache(maxsize=1)
def get_opensearch_client() -> OpenSearch:
    config = get_config()
    return create_opensearch_client(config.opensearch)


def get_autocomplete_repository() -> OpenSearchAutocompleteRepository:
    return OpenSearchAutocompleteRepository(
        client=get_opensearch_client(),
        config=get_config(),
    )


def get_search_service() -> SearchService:
    return SearchService(repository=get_autocomplete_repository())
