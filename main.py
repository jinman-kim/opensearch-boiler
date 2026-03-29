import uvicorn
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.api.v1.search_router import router as search_router
from app.core.dependencies import get_config

config = get_config()

app = FastAPI(
    title="Ontology Demo — E-commerce Autocomplete",
    version="0.1.0",
)

app.include_router(search_router)

TEMPLATE_DIR = Path(__file__).parent / "app" / "templates"


@app.get("/search-test", response_class=HTMLResponse)
def search_test_page():
    html = (TEMPLATE_DIR / "search_test.html").read_text(encoding="utf-8")
    return HTMLResponse(content=html)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=config.server.host,
        port=config.server.port,
        reload=config.server.reload,
    )
