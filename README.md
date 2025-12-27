# msc-langgraph-helpdesk (LangGraph POC)

An **AI-powered IT Helpdesk automation system** built as a proof-of-concept using **LangGraph** — a framework for building multi-agent workflows.

## How It Works

When a helpdesk ticket comes in (e.g., *"VPN down since this morning"*), it flows through this state machine:

```
┌─────────┐    ┌───────┐    ┌─────────┐    ┌──────────┐    ┌───────┐
│ TRIAGE  │───▶│ ROUTE │───▶│ RESOLVE │───▶│ VALIDATE │───▶│ SCORE │
└─────────┘    └───────┘    └─────────┘    └──────────┘    └───────┘
                   │                            │
                   ▼                            │
               [HANDOFF]◀───────────────────────┘
              (P1/Access)                  (if invalid)
```

| Node | What it does |
|------|--------------|
| **Triage** | Classifies the issue (Incident vs Access) and assigns priority (P1-P4) based on keywords |
| **Route** | Decides where to send it — P1s go to Major Incident team, Access issues to Service Desk, others to AI Resolver |
| **Resolve** | AI attempts to resolve eligible tickets |
| **Validate** | Checks if the resolution is acceptable |
| **Score** | Evaluates the outcome for quality metrics |

## Databases

Two SQLite databases:

- **helpdesk.db** — Operational database storing issues, AI decisions, assignments, and gamification data
  - Tables: `Issue`, `AiDecisionLog`, `IssueAssignment`, `GamificationLedger`, `KnowledgeArticle`, etc.
- **testmetrics.db** — Evaluation/experimentation database for tracking AI performance vs baselines
  - Tables: `ExperimentRun`, `ProposedOutcome`, `ProposedMetrics`, `BaselineMetrics`, `RunEvalSummary`, etc.

## Key Features

- Logs every AI decision with confidence scores for auditability
- Supports A/B testing and model evaluation via the test metrics database
- Uses rule-based classification (keyword matching) as a placeholder for real ML models

## Requirements

- Python 3.11+
- uv (https://docs.astral.sh/uv/)

## Quickstart (PowerShell)

```powershell
uv sync
uv run python -m helpdesk_ai.main
uv run pytest -q
```

Uncomment `TicketId` in `src/helpdesk_ai/main.py` to also write evaluation rows into `testmetrics.db`.
