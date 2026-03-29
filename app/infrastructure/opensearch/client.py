from __future__ import annotations

from opensearchpy import OpenSearch

from app.core.config import OpenSearchConfig


def create_opensearch_client(config: OpenSearchConfig) -> OpenSearch:
    hosts = [{"host": h.host, "port": h.port} for h in config.hosts]
    return OpenSearch(
        hosts=hosts,
        http_compress=True,
        use_ssl=False,
        verify_certs=False,
        timeout=config.timeout,
    )
