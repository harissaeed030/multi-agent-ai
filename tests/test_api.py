import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr, ValidationError

from app.config import Settings, settings
from app.main import app
from app.storage import get_task, save_task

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


def test_agent_step_limit_rejected(monkeypatch):
    monkeypatch.setattr(settings, "api_key", SecretStr(""))
    monkeypatch.setattr(settings, "max_agent_steps", 2)
    response = client.post(
        "/tasks",
        json={"task": "Check bounded agent delegation", "agents": ["research", "analysis", "review"]},
    )
    assert response.status_code == 422
    assert "maximum is 2" in response.json()["detail"]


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


def test_task_update_preserves_original_created_at(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "storage.db"))
    save_task("task-1", "first", "running", {"status": "running"})
    original = get_task("task-1")
    save_task("task-1", "first", "completed", {"status": "completed"})
    updated = get_task("task-1")
    assert updated["created_at"] == original["created_at"]
    assert updated["status"] == "completed"
    assert updated["payload"] == {"status": "completed"}


def test_production_requires_api_key():
    with pytest.raises(ValidationError):
        Settings(app_env="production", api_key=SecretStr(""))
    assert Settings(app_env="production", api_key=SecretStr("configured")).app_env == "production"
