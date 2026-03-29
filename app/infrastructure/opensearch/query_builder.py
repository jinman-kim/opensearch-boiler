from __future__ import annotations

from app.core.config import AutocompleteConfig

# 한국어 초성 매핑 테이블
CHOSUNG_MAP: dict[str, str] = {
    "ㄱ": "[가-깋]", "ㄲ": "[까-낗]", "ㄴ": "[나-닣]", "ㄷ": "[다-딯]",
    "ㄸ": "[따-띻]", "ㄹ": "[라-맇]", "ㅁ": "[마-밓]", "ㅂ": "[바-빟]",
    "ㅃ": "[빠-삫]", "ㅅ": "[사-싷]", "ㅆ": "[싸-앃]", "ㅇ": "[아-잏]",
    "ㅈ": "[자-짛]", "ㅉ": "[짜-찧]", "ㅊ": "[차-칳]", "ㅋ": "[카-킿]",
    "ㅌ": "[타-팋]", "ㅍ": "[파-핗]", "ㅎ": "[하-힣]",
}

CHOSUNG_SET = set(CHOSUNG_MAP.keys())


def _is_all_chosung(text: str) -> bool:
    return all(ch in CHOSUNG_SET for ch in text if not ch.isspace())


def _build_chosung_regex(text: str) -> str:
    pattern_parts: list[str] = []
    for ch in text:
        if ch in CHOSUNG_MAP:
            pattern_parts.append(CHOSUNG_MAP[ch])
        elif ch == " ":
            pattern_parts.append(".*")
        else:
            pattern_parts.append(ch)
    return "".join(pattern_parts)


class AutocompleteQueryBuilder:
    """OpenSearch DSL 쿼리를 빌드하는 클래스."""

    def __init__(self, config: AutocompleteConfig, index: str):
        self._config = config
        self._index = index

    def build(self, query: str, size: int | None = None) -> dict:
        result_size = size or self._config.max_results
        query_text = query.strip()

        if not query_text:
            return self._empty_query()

        # 초성만으로 이루어진 쿼리인 경우 regexp 사용
        if _is_all_chosung(query_text):
            return self._build_chosung_query(query_text, result_size)

        return self._build_ngram_query(query_text, result_size)

    def _empty_query(self) -> dict:
        return {"size": 0, "query": {"match_none": {}}}

    def _build_chosung_query(self, query: str, size: int) -> dict:
        regex_pattern = _build_chosung_regex(query)
        body: dict = {
            "size": size,
            "query": {
                "bool": {
                    "should": [
                        {
                            "regexp": {
                                "name": {
                                    "value": f".*{regex_pattern}.*",
                                    "flags": "ALL",
                                }
                            }
                        },
                        {
                            "regexp": {
                                "name.keyword": {
                                    "value": f".*{regex_pattern}.*",
                                    "flags": "ALL",
                                }
                            }
                        },
                    ],
                    "minimum_should_match": 1,
                }
            },
            "_source": ["name", "category", "brand"],
        }
        return body

    def _build_ngram_query(self, query: str, size: int) -> dict:
        body: dict = {
            "size": size,
            "query": {
                "bool": {
                    "should": [
                        {
                            "match": {
                                "name.ngram": {
                                    "query": query,
                                    "operator": "and",
                                }
                            }
                        },
                        {
                            "match_phrase": {
                                "name": {
                                    "query": query,
                                    "boost": 2.0,
                                }
                            }
                        },
                        {
                            "match": {
                                "name": {
                                    "query": query,
                                    "boost": 1.5,
                                }
                            }
                        },
                    ],
                    "minimum_should_match": 1,
                }
            },
            "_source": ["name", "category", "brand"],
        }

        if self._config.highlight:
            body["highlight"] = {
                "fields": {
                    "name": {
                        "pre_tags": ["<em>"],
                        "post_tags": ["</em>"],
                    }
                }
            }

        return body
