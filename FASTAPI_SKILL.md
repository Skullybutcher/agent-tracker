# SKILL: FastAPI + Pydantic v2

A quick reference for building FastAPI apps with Pydantic v2 validation.
Use this file as context when prompting GitHub Copilot.

---

## Project Structure (Standard)

```
project/
├── main.py          # App entry point, router registration
├── models.py        # Pydantic models (input/output shapes)
├── storage.py       # In-memory or DB state
├── utils.py         # Pure helper functions
├── routes/
│   ├── __init__.py
│   ├── agents.py    # One router per domain
│   └── usage.py
└── requirements.txt
```

---

## App Bootstrap (main.py)

```python
from fastapi import FastAPI
from routes.agents import router as agents_router
from routes.usage import router as usage_router

app = FastAPI(title="My API", version="1.0.0")

app.include_router(agents_router)
app.include_router(usage_router)

@app.get("/")
def health():
    return {"status": "ok"}
```

Run: `uvicorn main:app --reload`
Docs: `http://localhost:8000/docs`

---

## Pydantic v2 Models (models.py)

```python
from pydantic import BaseModel, Field
from typing import Optional

class AgentCreate(BaseModel):
    name: str = Field(..., description="Unique agent name")
    description: str = Field(..., description="What this agent does")
    endpoint: str = Field(..., description="Agent's callable URL")

class AgentResponse(AgentCreate):
    id: str
    tags: list[str] = []

class UsageLog(BaseModel):
    caller: str
    target: str
    units: int = Field(..., gt=0, description="Must be positive")
    request_id: str
```

**Rules:**
- `Field(...)` means required (no default)
- `Field(default=...)` makes it optional
- `list[str] = []` — default to empty list, NOT `None`
- Pydantic v2 validates automatically; missing fields → 422 response

---

## APIRouter Pattern (routes/agents.py)

```python
from fastapi import APIRouter, HTTPException
from models import AgentCreate, AgentResponse
import storage, uuid

router = APIRouter(prefix="/agents", tags=["Agents"])

@router.post("/", response_model=AgentResponse)
def create_agent(agent: AgentCreate):
    if agent.name in storage.agents:
        raise HTTPException(status_code=409, detail="Agent already exists")
    
    new_agent = {
        "id": str(uuid.uuid4()),
        "name": agent.name,
        "description": agent.description,
        "endpoint": agent.endpoint,
        "tags": []
    }
    storage.agents[agent.name] = new_agent
    return new_agent

@router.get("/", response_model=list[AgentResponse])
def list_agents():
    return list(storage.agents.values())
```

**Search (no prefix — register separately or use top-level):**

```python
from fastapi import Query

@app.get("/search")   # In main.py, or use a standalone router
def search_agents(q: str = Query(..., description="Search term")):
    q_lower = q.lower()
    return [
        a for a in storage.agents.values()
        if q_lower in a["name"].lower() or q_lower in a["description"].lower()
    ]
```

---

## HTTP Error Responses

```python
from fastapi import HTTPException

# 404 Not Found
raise HTTPException(status_code=404, detail="Agent not found")

# 409 Conflict
raise HTTPException(status_code=409, detail="Agent already exists")

# 400 Bad Request (manual validation)
raise HTTPException(status_code=400, detail="Missing required field: units")
```

**422 is automatic** — Pydantic raises it when request body doesn't match the model.
Do NOT manually raise 422.

---

## Idempotency Pattern (Deduplication by request_id)

```python
# In storage.py
seen_request_ids: set = set()
usage_totals: dict = {}   # {"AgentName": total_units}

# In route handler
def log_usage(log: UsageLog):
    if log.target not in storage.agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if log.request_id in storage.seen_request_ids:
        return {"status": "duplicate", "message": "request_id already processed"}
    
    # Only reaches here if truly new
    storage.seen_request_ids.add(log.request_id)
    storage.usage_totals[log.target] = storage.usage_totals.get(log.target, 0) + log.units
    return {"status": "ok"}
```

**Order matters:** Always check `request_id` AFTER validating the target agent exists.

---

## Query Parameters

```python
from fastapi import Query

# Required query param
@app.get("/search")
def search(q: str = Query(...)):   # ... means required

# Optional with default
@app.get("/agents")
def list_agents(limit: int = Query(10)):
```

---

## Response Models

Always use `response_model=` on route decorators to control what gets returned:

```python
@router.post("/agents", response_model=AgentResponse)
def create(agent: AgentCreate):
    ...
    return storage_dict   # FastAPI auto-coerces to AgentResponse shape
```

---

## In-Memory Storage (storage.py)

```python
# Module-level state — survives across requests during server lifetime
agents: dict = {}            # str -> dict
usage_logs: list = []        # list of dicts
seen_request_ids: set = set()
usage_totals: dict = {}      # str -> int
```

**Import in routes:**
```python
import storage
storage.agents["MyAgent"] = {...}   # Mutates the module-level dict
```

Do NOT do `from storage import agents` — you get a local copy that won't persist mutations correctly for dicts reassigned, though mutation of existing dict is fine.
Safe pattern: always use `import storage` and access via `storage.agents`.

---

## Common Pitfalls

| Mistake | Fix |
|---|---|
| `from storage import agents` then reassign | Use `import storage; storage.agents = ...` |
| Returning raw dict when response_model expects model | FastAPI coerces — just return the dict |
| `list[str] = None` as default | Use `list[str] = []` |
| Raising `ValidationError` manually | Raise `ValueError` inside a validator instead |
| Router prefix duplicating in path | `/agents` prefix + `@router.get("/")` = `/agents/` |
| Using `@app.get` in routes/ file | Use `@router.get` and include router in main.py |

---

## Testing Your API (No test framework needed)

Open `http://localhost:8000/docs` (Swagger UI — built into FastAPI).

Or use curl:
```bash
# Register an agent
curl -X POST http://localhost:8000/agents \
  -H "Content-Type: application/json" \
  -d '{"name":"DocParser","description":"Extracts data from PDFs","endpoint":"https://api.example.com/parse"}'

# Search
curl "http://localhost:8000/search?q=pdf"

# Log usage
curl -X POST http://localhost:8000/usage \
  -H "Content-Type: application/json" \
  -d '{"caller":"AgentA","target":"DocParser","units":10,"request_id":"abc123"}'

# Usage summary
curl http://localhost:8000/usage-summary
```
