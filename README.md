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
```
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
```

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
To handle billing securely, I'd build strict idempotency into the core workflow. Every incoming API call would have its request_id checked against a transactional database to see if it was already processed. If a duplicate is found, the system simply returns the cached success response rather than hitting the billing counter again. I actually had to think through a similar safeguard while building the backend for CogniStream to ensure we didn't duplicate heavy video processing tasks.

### Q2: How would you store this data if scale increases to 100K agents?
At that scale, in-memory storage or a basic SQLite setup would bottleneck quickly. I would migrate the main agent registry and usage logs to a robust, managed relational database like AWS RDS running PostgreSQL—similar to the cloud infrastructure I set up for the FamilyVault app. Then, to handle the massive volume of read requests for agent discovery and search, I'd put a Redis caching layer in front of the database to keep latency low.

---

## AI Usage Reflection
a. Did you use ChatGPT or another AI tool while answering this assignment?

```Yes, I used Claude and VS Code GitHub Copilot.```

b. If yes, which tool, which sections did you use it for, and how did you modify the outputs?

```I used Claude primarily for the initial planning phase. I treated it as a sounding board to sketch out the overall project architecture and system design, ensuring my approach to things like the idempotency logic and routing structure was sound before writing any code. Once I had my plan, I used VS Code Copilot during the implementation phase to help auto-complete boilerplate code, such as the Pydantic models and basic FastAPI route definitions. I actively modified Copilot's suggestions to ensure they strictly adhered to the provided project constraints, like utilizing ConfigDict(extra="forbid") and the exact dictionary structures required for the in-memory storage.```

c. What did you choose not to rely on AI for, and why?

```I did not rely on AI for the core business logic, verifying the idempotency workflow, or deciding the overall project structure. I wanted to ensure the logic was fully sound, maintainable, and driven by my own architectural decisions. I also manually wrote the extract_tags function to keep it as a simple, pure Python implementation without unnecessary complexity.```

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

