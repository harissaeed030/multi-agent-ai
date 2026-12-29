from fastapi.testclient import TestClient
from app.main import app
from app.config import settings
from pydantic import SecretStr

client = TestClient(app)

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_agents_list(monkeypatch):
    monkeypatch.setattr(settings, "api_key", SecretStr(""))
    response = client.get("/agents")
    assert response.status_code == 200
    assert {a["name"] for a in response.json()} >= {"analysis", "security", "review"}

def test_task_requires_approval_by_default(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "api_key", SecretStr(""))
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "test.db"))
    response = client.post("/tasks", json={"task": "Design a safe agent workflow"})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "awaiting_approval"
    assert body["approval_required"] is True
    assert len(body["results"]) == 3

def test_unknown_agent_rejected(monkeypatch):
    monkeypatch.setattr(settings, "api_key", SecretStr(""))
    response = client.post("/tasks", json={"task": "Do a task", "agents": ["missing"]})
    assert response.status_code == 422

def test_api_key_enforced(monkeypatch):
    monkeypatch.setattr(settings, "api_key", SecretStr("secret"))
    response = client.get("/agents", headers={"X-API-Key": "wrong"})
    assert response.status_code == 401

def test_task_approval_records_decision(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "api_key", SecretStr(""))
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "approval.db"))
    created = client.post("/tasks", json={"task": "Review deployment plan"}).json()
    response = client.post(
        f"/tasks/{created['task_id']}/approval",
        json={"approved": False, "reason": "Needs security review"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "rejected"
