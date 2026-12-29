import json
import sqlite3
from pathlib import Path
from typing import Any
from .config import settings

def connect():
    path = Path(settings.database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS tasks (
        task_id TEXT PRIMARY KEY, task TEXT NOT NULL, status TEXT NOT NULL,
        payload TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
    db.commit()
    return db

def save_task(task_id: str, task: str, status: str, payload: dict[str, Any]):
    with connect() as db:
        db.execute("INSERT OR REPLACE INTO tasks(task_id,task,status,payload) VALUES(?,?,?,?)",
                   (task_id, task, status, json.dumps(payload)))

def get_task(task_id: str):
    with connect() as db:
        row = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        if not row:
            return None
        item = dict(row)
        item["payload"] = json.loads(item["payload"])
        return item

def recent_tasks(limit: int = 50):
    with connect() as db:
        rows = db.execute("SELECT task_id,task,status,created_at FROM tasks ORDER BY created_at DESC LIMIT ?",
                          (min(max(limit, 1), 100),)).fetchall()
        return [dict(row) for row in rows]
