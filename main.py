from __future__ import annotations

from fastapi import FastAPI

from routes.agents import router as agents_router
from routes.agents import search_router
from routes.usage import router as usage_router
from routes.usage import summary_router


app = FastAPI(title="Agent Discovery Platform", version="1.0.0")

app.include_router(agents_router)
app.include_router(search_router)
app.include_router(usage_router)
app.include_router(summary_router)


@app.get("/health")
def health() -> dict[str, str]:
	return {"status": "ok", "message": "Agent Platform running"}

