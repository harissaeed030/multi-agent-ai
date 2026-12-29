from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from .config import settings
from .agents import registry
from .orchestrator import run_task
from .schemas import TaskRequest, ApprovalRequest
from .storage import get_task, recent_tasks, save_task

app = FastAPI(title="Multi-Agent AI Platform", version="0.1.0",
              description="Safe, approval-aware multi-agent orchestration API")

def authorize(x_api_key: str | None):
    expected = settings.api_key.get_secret_value()
    if expected and x_api_key != expected:
        raise HTTPException(status_code=401, detail="Invalid API key")

@app.get("/health")
def health():
    return {"status": "ok", "environment": settings.app_env}

@app.get("/agents")
def list_agents(x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    return [{"name": a.name, "description": a.description} for a in registry().values()]

@app.post("/tasks")
def create_task(request: TaskRequest, x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    try:
        return run_task(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@app.get("/tasks")
def list_tasks(x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    return recent_tasks()

@app.get("/tasks/{task_id}")
def task_detail(task_id: str, x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    item = get_task(task_id)
    if not item:
        raise HTTPException(status_code=404, detail="Task not found")
    return item

@app.post("/tasks/{task_id}/approval")
def approve_task(task_id: str, request: ApprovalRequest, x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    item = get_task(task_id)
    if not item:
        raise HTTPException(status_code=404, detail="Task not found")
    if item["status"] != "awaiting_approval":
        raise HTTPException(status_code=409, detail="Task is not awaiting approval")
    status = "approved" if request.approved else "rejected"
    payload = item["payload"]
    payload["status"] = status
    payload["approval_reason"] = request.reason
    payload["approval_required"] = False
    save_task(task_id, item["task"], status, payload)
    return {"task_id": task_id, "status": status}

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>
    <title>Multi-Agent AI</title><style>body{font:16px system-ui;max-width:900px;margin:3rem auto;padding:0 1rem;background:#101827;color:#e5e7eb}
    .card{background:#1e293b;padding:1.2rem;border-radius:14px;margin:1rem 0}code{color:#93c5fd}</style></head>
    <body><h1>Multi-Agent AI</h1><p>Orchestration control plane</p><div class='card'>
    <h2>API status</h2><p>Healthy service · <code>/health</code></p><p>Interactive API docs: <a href='/docs'>/docs</a></p>
    <p>Available agents: <code>/agents</code> · Tasks: <code>/tasks</code></p></div>
    <div class='card'><h2>Safety</h2><p>Tasks default to awaiting human approval. External tools are not enabled in this foundation.</p></div>
    </body></html>"""
