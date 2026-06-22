# InspectFlow-AI

![InspectFlow-AI Title Animation](images/title-animation.gif)

> **How I Automated Restaurant Health Violation Triage Using Multi-Agent LangGraph and Regulation RAG**

InspectFlow-AI is an experimental proof-of-concept that routes food-safety inspection findings through a coordinated multi-agent pipeline. Instead of manually sorting violation notes, assigning severity, and looking up FDA Food Code references, this PoC demonstrates how LangGraph orchestration, specialist agents, and a lightweight regulation knowledge base can produce structured triage reports with corrective actions and follow-up schedules.

This repository accompanies a personal Dev.to article. It is **not** production software and was built as a solo learning experiment.

---

## Problem Statement

County health inspectors routinely document dozens of violations per establishment visit. Back-office staff must:

1. Categorize each finding (temperature, cross-contamination, pest evidence, etc.)
2. Assign severity aligned with public-health risk
3. Attach applicable regulatory citations
4. Recommend corrective actions with re-inspection timelines

In my experience experimenting with manual triage workflows, the bottleneck is not writing the initial notes — it is the repetitive classification and lookup work that follows. InspectFlow-AI explores whether agent specialization plus graph-based orchestration can compress that downstream effort.

---

## Architecture Overview

![System Architecture](images/architecture_diagram.png)

| Layer | Components | Responsibility |
|-------|------------|----------------|
| Client | Rich CLI, HTML dashboard | Submit violations, visualize triage output |
| API | FastAPI | REST endpoints, CORS, health checks |
| Orchestration | LangGraph `StateGraph` | Sequential multi-agent workflow per violation |
| Agents | Classifier, Severity, Regulation, Action Planner | Domain-specific reasoning steps |
| Knowledge | Regulation index (lexical RAG) | FDA Food Code chunk retrieval |

![Agent Sequence](images/sequence_diagram.png)

![Workflow Flow](images/flow_diagram.png)

---

## Agent Design

Each violation passes through four specialist agents orchestrated by a coordinator:

| Agent | Input | Output |
|-------|-------|--------|
| **Classifier** | Free-text violation + inspector notes | `ViolationCategory` enum |
| **Severity** | Category + text signals | `critical`, `major`, `minor`, or `advisory` |
| **Regulation** | Category + description | Matched FDA code references |
| **Action Planner** | Category + severity | Corrective steps + follow-up days |

LangGraph manages state (`violations`, `results`, `index`) and loops until all items are processed.

---

## Project Structure

```
InspectFlow-AI/
├── main.py                 # CLI entry point with Rich table output
├── requirements.txt
├── data/
│   └── sample_violations.json
├── frontend/
│   └── index.html          # Dashboard UI (served by FastAPI)
├── images/
│   ├── title_diagram.png
│   ├── architecture_diagram.png
│   ├── sequence_diagram.png
│   ├── flow_diagram.png
│   ├── title-animation.gif
│   └── triage-stats-chart.png
├── src/
│   ├── analytics.py        # Matplotlib severity/category charts
│   └── inspectflow/
│       ├── agents/
│       │   ├── graph.py    # LangGraph workflow
│       │   └── specialists.py
│       ├── api/
│       │   └── server.py   # FastAPI application
│       ├── knowledge/
│       │   └── regulations.py
│       └── models/
│           └── schemas.py
└── tests/
    └── test_triage.py
```

---

## Quick Start

### Prerequisites

- Python 3.11+
- `pip` and `venv`

### Installation

```bash
git clone https://github.com/aniket-work/InspectFlow-AI.git
cd InspectFlow-AI
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Run CLI Triage

```bash
python main.py
```

Expected output includes a severity breakdown table and average confidence score.

### Run API + Dashboard

```bash
cd src
uvicorn inspectflow.api.server:app --reload --port 8000
```

Open `http://localhost:8000` and click **Run Sample Triage**.

### Run Tests

```bash
pytest tests/ -v
```

### Generate Analytics Chart

```bash
python src/analytics.py
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Service health check |
| `GET` | `/api/violations/sample` | Load demo violation batch |
| `POST` | `/api/triage/sample` | Triage demo batch end-to-end |
| `POST` | `/api/triage` | Triage custom violation list |
| `POST` | `/api/triage/one` | Triage single violation |

---

## Sample Results

Running the included `Harbor Grill & Bistro` dataset typically yields:

| Metric | Typical Value |
|--------|---------------|
| Violations processed | 8 |
| Critical findings | 3 |
| Major findings | 5 |
| Average agent confidence | ~85% |
| Average follow-up window | ~5 days |

![Triage Statistics](images/triage-stats-chart.png)

---

## Tech Stack

- **Python 3.11** — core runtime
- **LangGraph** — agent workflow orchestration
- **FastAPI** — REST API and dashboard hosting
- **Pydantic v2** — schema validation
- **Rich** — terminal reporting
- **Matplotlib** — severity distribution charts

---

## Limitations (Experimental PoC)

This project intentionally simplifies several production concerns:

- Regulation retrieval uses lexical overlap, not embedding-based vector search
- No persistent database; violations are loaded from JSON fixtures
- Agent logic is rule-driven rather than LLM-powered
- No authentication on API endpoints

These constraints keep the PoC focused on orchestration patterns rather than model tuning.

---

## License

MIT License — use freely for learning and experimentation.

---

## Author

Built as a personal experiment by [aniket-work](https://github.com/aniket-work).

**Disclaimer:** The views expressed in the accompanying article are my own and do not represent any employer or organization. This code is experimental and may contain errors.
