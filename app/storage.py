import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

from .config import settings


def connect() -> sqlite3.Connection:
    path = Path(settings.database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA busy_timeout = 10000")
    db.execute("PRAGMA journal_mode = WAL")
    db.execute("""CREATE TABLE IF NOT EXISTS tasks (
        task_id TEXT PRIMARY KEY,
        task TEXT NOT NULL,
        status TEXT NOT NULL,
        payload TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    db.commit()
    return db


def save_task(task_id: str, task: str, status: str, payload: dict[str, Any]) -> None:
    serialized = json.dumps(payload, ensure_ascii=False, allow_nan=False)
    with closing(connect()) as db:
        with db:
            db.execute(
                """INSERT INTO tasks(task_id, task, status, payload)
                   VALUES(?, ?, ?, ?)
                   ON CONFLICT(task_id) DO UPDATE SET
                       task = excluded.task,
                       status = excluded.status,
                       payload = excluded.payload""",
                (task_id, task, status, serialized),
            )


def get_task(task_id: str):
    with closing(connect()) as db:
        row = db.execute(
            "SELECT * FROM tasks WHERE task_id = ?", (task_id,)
        ).fetchone()
        if row is None:
            return None
        item = dict(row)
        item["payload"] = json.loads(item["payload"])
        return item


def recent_tasks(limit: int = 50):
    bounded_limit = min(max(limit, 1), 100)
    with closing(connect()) as db:
        rows = db.execute(
            """SELECT task_id, task, status, created_at
               FROM tasks ORDER BY created_at DESC, task_id DESC LIMIT ?""",
            (bounded_limit,),
        ).fetchall()
        return [dict(row) for row in rows]
