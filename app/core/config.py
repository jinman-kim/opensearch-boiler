from __future__ import annotations

import yaml
from pathlib import Path
from pydantic import BaseModel, Field


class ServerConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True


class OpenSearchHostConfig(BaseModel):
    host: str = "localhost"
    port: int = 9200


class OpenSearchConfig(BaseModel):
    hosts: list[OpenSearchHostConfig] = Field(default_factory=lambda: [OpenSearchHostConfig()])
    index: str = "products"
    timeout: int = 5


class Neo4jConfig(BaseModel):
    uri: str = "bolt://localhost:7687"
    user: str = "neo4j"
    password: str = "password"


class AutocompleteConfig(BaseModel):
    max_results: int = 10
    min_query_length: int = 1
    ngram_min: int = 2
    ngram_max: int = 3
    highlight: bool = True


class SearchConfig(BaseModel):
    mode: str = "opensearch"
    autocomplete: AutocompleteConfig = Field(default_factory=AutocompleteConfig)


class AppConfig(BaseModel):
    server: ServerConfig = Field(default_factory=ServerConfig)
    opensearch: OpenSearchConfig = Field(default_factory=OpenSearchConfig)
    neo4j: Neo4jConfig = Field(default_factory=Neo4jConfig)
    search: SearchConfig = Field(default_factory=SearchConfig)


def load_config(path: str | Path = "config.yaml") -> AppConfig:
    config_path = Path(path)
    if not config_path.exists():
        return AppConfig()

    with open(config_path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}

    return AppConfig.model_validate(raw)
