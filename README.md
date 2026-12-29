# Multi-Agent AI Platform

A standalone, extensible multi-agent orchestration service. This first delivery establishes a runnable API/control-plane foundation; it does not claim autonomous production execution and does not enable external side-effecting tools.

## Included
- FastAPI service with OpenAPI docs at `/docs`
- Agent registry: research, analysis, coding, security and review
- Sequential task orchestration with bounded agent steps
- SQLite task persistence
- Human approval/rejection endpoint
- Optional API-key protection via `X-API-Key`
- Dockerfile, Compose setup, CI workflow and pytest suite
- Minimal control-plane landing page

## Quick start
Python 3.11+ recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env
uvicorn app.main:app --reload
```

Open http://localhost:8000 and http://localhost:8000/docs.

Run tests: `pytest`

## API
- `GET /health` health check
- `GET /agents` agent registry
- `POST /tasks` execute selected agents
- `GET /tasks` recent tasks
- `GET /tasks/{task_id}` task detail
- `POST /tasks/{task_id}/approval` approve or reject a task

Example:
```bash
curl -X POST http://localhost:8000/tasks -H 'Content-Type: application/json' \
  -d '{"task":"Create a secure onboarding plan","agents":["research","analysis","security","review"]}'
```

## Security boundaries
- Tasks require approval by default. Approval records a human decision; it does not execute an external action.
- No shell, browser, filesystem, payment, deployment or other side-effecting tool is enabled.
- Set a strong `API_KEY` before exposing the service to a network.
- Keep credentials in environment variables or a secret manager; never commit `.env`.
- Use a private network, TLS termination, backups and a production database before production use.

## Roadmap (not yet implemented)
Provider-backed LLM calls, async job queue, durable workflow engine, RBAC/users/tenancy, MCP tool sandbox, vector memory/RAG, streaming, rate limits, observability, full frontend task console and deployment hardening.

## Status
This is a foundation release, not a fully autonomous or production-certified multi-agent product. Review and complete the roadmap before enabling real-world actions.
