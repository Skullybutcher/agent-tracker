# Agent Discovery Platform

One-line description: A lightweight REST API for registering, discovering, and tracking usage between agents — built with FastAPI and Python.

---

## Tech Stack
- Python 3.10+
- FastAPI + Uvicorn
- Pydantic v2
- Streamlit (UI dashboard)
- In-memory storage (dict + set)

---

## Project Structure
Show this exact tree:
agent-platform/
├── main.py
├── models.py
├── storage.py
├── utils.py
├── ui.py
├── routes/
│   ├── __init__.py
│   ├── agents.py
│   └── usage.py
├── requirements.txt
└── README.md

---

## How to Run

### 0. Setup (recommended)
Create and activate a virtual environment, then install dependencies.

Windows (PowerShell):
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS/Linux (bash/zsh):
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 1. Install dependencies
pip install -r requirements.txt

### 2. Start the API server
uvicorn main:app --reload --port 8000

### 3. Start the UI (optional, separate terminal)
streamlit run ui.py

API docs auto-available at: http://localhost:8000/docs

---

## API Endpoints

Show a markdown table with columns: Method | Endpoint | Description

| Method | Endpoint | Description |
|---|---|---|
| POST | /agents | Register a new agent |
| GET | /agents | List all registered agents |
| GET | /search?q= | Search agents by name or description |
| POST | /usage | Log a usage event between agents |
| GET | /usage-summary | Get total usage units per agent |

For full request/response details, see API_DOCS.md and the interactive docs at http://localhost:8000/docs.

---

## Bonus Features

### Auto Tag Generation (REQ 4 — Option B)
Every agent registered via POST /agents automatically gets tags extracted from its description.
No LLM used — pure Python keyword extraction with stopword filtering.

Example:
Input description: "Extracts structured data from PDFs"
Generated tags: ["extracts", "structured", "data", "pdfs"]

Logic lives in utils.py → extract_tags()

---

## Design Decisions

### Idempotency
POST /usage accepts a request_id field. If the same request_id is sent twice,
the second call is ignored and returns {"status": "duplicate"}.
This prevents double-counting usage without needing a database.

### Error Handling
- Missing fields → 422 (automatic via Pydantic)
- Unknown target agent → 404
- Duplicate agent name → 409
- Duplicate request_id → 200 with duplicate status (not an error, intentional)

---

## Design Questions

### Q1: How would you support billing without double charging at scale?
The idempotency key (request_id) approach already in this system is the foundation.
In production: persist seen request_ids in a DB table with a unique constraint —
any retry will hit a constraint violation before touching the billing table.
Maintain a separate billing_events table written to only after deduplication passes.
For retries, return the original billed amount. This guarantees exactly-once billing
even under network failures or client retries.

### Q2: How would you store this data if scale increases to 100K agents?
Replace in-memory dicts with SQLite first — zero application code changes needed with SQLAlchemy.
For 100K+ agents, move to PostgreSQL: index on name (exact lookup), GIN index on description
for full-text search powering the /search endpoint (using ts_vector instead of ILIKE).
usage_totals becomes an aggregated materialized view refreshed on each insert,
avoiding full-table scans on every GET /usage-summary.

---

## AI Usage Reflection

[LEAVE THIS SECTION BLANK WITH PLACEHOLDER]
- Did you use AI tools?
- Which sections?
- What did you not rely on AI for?

(Fill this in manually before submitting)

---

## Screenshots

Place these images under a local folder like `screenshots/` and update paths if needed.

Screenshot 1 — Swagger UI (/docs page showing all 5 routes collapsed)
![Swagger UI](screenshots/swagger-ui.png)

Screenshot 2 — Streamlit Overview page (2 agents registered + metrics visible)
![Streamlit Overview](screenshots/ui-overview-page.png)

Screenshot 3 — Successful agent registration page
![Successful Registration](screenshots/ui-sucess-registration.png)

Screenshot 4 — Streamlit Search page
![Streamlit Search](screenshots/ui-search-agents.png)

Screenshot 5 — Streamlit Usage logging page
![Streamlit Usage](screenshots/ui-usage-page.png)

