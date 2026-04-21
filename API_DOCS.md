# Agent Discovery Platform API

Write a detailed API reference document in markdown for the Agent Discovery Platform.
Base URL: <http://localhost:8000>

Format every endpoint the same way — no deviations.

---

## POST /agents

**Description:** Register a new agent in the system.

**Request Body (JSON):**

| Field       | Type   | Required | Description               |
|-------------|--------|----------|---------------------------|
| name        | string | yes      | Unique identifier name    |
| description | string | yes      | What the agent does       |
| endpoint    | string | yes      | Callable URL of the agent |

**Success Response — 200:**

```json
{
  "id": "848a6d1e-51e1-4c46-8d9b-a0edd2de29b0",
  "name": "DocParser",
  "description": "Extracts structured data from PDFs",
  "endpoint": "http://example/docparser",
  "tags": ["extracts", "structured", "data", "pdfs"]
}
```

Note: tags are auto-generated from description on registration. No input required.

**Error Responses:**

| Status | Condition           | Response body                          |
|--------|---------------------|----------------------------------------|
| 409    | Name already exists | {"detail": "Agent already exists"}     |
| 422    | Missing field       | {"detail": [{loc, msg, type}]}         |

---

## GET /agents

**Description:** Returns all registered agents.

**No request body or query params.**

**Success Response — 200:**

```json
[
  {
    "id": "...",
    "name": "DocParser",
    "description": "Extracts structured data from PDFs",
    "endpoint": "http://example/docparser",
    "tags": ["extracts", "structured", "data", "pdfs"]
  }
]
```

Returns empty array [] if no agents registered.

---

## GET /search?q={query}

**Description:** Search agents by name or description. Case-insensitive.

**Query Parameter:**

| Param | Type   | Required | Description |
|-------|--------|----------|-------------|
| q     | string | yes      | Search term |

**Success Response — 200:**
Returns array of matching agents in same shape as GET /agents.
Returns [] if no matches found.

**Example:** GET /search?q=pdf → returns agents whose name or description contains "pdf"

---

## POST /usage

**Description:** Log a usage event from one agent calling another.

**Request Body (JSON):**

| Field      | Type    | Required | Description                    |
|------------|---------|----------|--------------------------------|
| caller     | string  | yes      | Name of the calling agent      |
| target     | string  | yes      | Name of the agent being called |
| units      | integer | yes      | Number of usage units consumed |
| request_id | string  | yes      | Unique ID for idempotency      |

**Idempotency:** If the same request_id is sent more than once, only the first call
is counted. Subsequent calls return a duplicate status — not an error.

**Success Response — 200 (new):**

```json
{"status": "ok", "message": "Usage logged"}
```

**Success Response — 200 (duplicate):**

```json
{"status": "duplicate", "message": "request_id already processed"}
```

**Error Responses:**

| Status | Condition              | Response body                    |
|--------|------------------------|----------------------------------|
| 404    | Target agent not found | {"detail": "Agent not found"}    |
| 422    | Missing field          | {"detail": [{loc, msg, type}]}   |

---

## GET /usage-summary

**Description:** Returns total usage units consumed per target agent.

**No request body or query params.**

**Success Response — 200:**

```json
{
  "DocParser": 120,
  "Summarizer": 80
}
```

Returns {} if no usage has been logged.

---

## Quick Reference — curl Examples

### Register an agent

```bash
curl -X POST http://localhost:8000/agents \
  -H "Content-Type: application/json" \
  -d '{"name":"DocParser","description":"Extracts structured data from PDFs","endpoint":"http://example/docparser"}'
```

### List all agents

```bash
curl http://localhost:8000/agents
```

### Search agents

```bash
curl "http://localhost:8000/search?q=pdf"
```

### Log usage

```bash
curl -X POST http://localhost:8000/usage \
  -H "Content-Type: application/json" \
  -d '{"caller":"AgentA","target":"DocParser","units":10,"request_id":"req-001"}'
```

### Get usage summary

```bash
curl http://localhost:8000/usage-summary
```

---

## Interactive Docs

FastAPI auto-generates interactive API docs. With the server running:

- Swagger UI: <http://localhost:8000/docs>
- ReDoc:       <http://localhost:8000/redoc>

---
