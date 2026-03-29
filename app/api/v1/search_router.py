from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.v1.search_schema import AutocompleteItemResponse, AutocompleteResponse
from app.core.dependencies import get_config, get_search_service
from app.core.config import AppConfig
from app.domain.search.service import SearchService

router = APIRouter(prefix="/api/v1/search", tags=["search"])


@router.get("/autocomplete", response_model=AutocompleteResponse)
def autocomplete(
    query: str = Query(..., min_length=1, description="검색어"),
    size: int | None = Query(None, ge=1, le=50, description="결과 수"),
    service: SearchService = Depends(get_search_service),
    config: AppConfig = Depends(get_config),
) -> AutocompleteResponse:
    max_results = size or config.search.autocomplete.max_results
    result = service.autocomplete(query=query, max_results=max_results)

    items = [
        AutocompleteItemResponse(
            name=item.name,
            category=item.category,
            brand=item.brand,
            score=item.score,
            highlight=item.highlight,
        )
        for item in result.items
    ]

    return AutocompleteResponse(query=result.query, total=result.total, items=items)
