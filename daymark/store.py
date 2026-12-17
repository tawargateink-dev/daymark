from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Iterator

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    slot TEXT NOT NULL DEFAULT 'anytime',
    note TEXT NOT NULL DEFAULT '',
    active INTEGER NOT NULL DEFAULT 1,
    position INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS checks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    done_at TEXT NOT NULL,
    UNIQUE(task_id, day)
);
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""

SLOTS = ("morning", "afternoon", "evening", "anytime")


class Database:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    def get_setting(self, key: str, default: str = "") -> str:
        self.initialize()
        with self.connect() as conn:
            row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
            return row[0] if row else default

    def set_setting(self, key: str, value: str) -> None:
        self.initialize()
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO settings(key,value) VALUES(?,?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, str(value)),
            )

    def tasks(self, active_only: bool = True) -> list[dict[str, Any]]:
        self.initialize()
        where = "WHERE active=1" if active_only else ""
        with self.connect() as conn:
            rows = conn.execute(f"SELECT * FROM tasks {where} ORDER BY position, id").fetchall()
        return [dict(row) for row in rows]

    def add_task(self, name: str, slot: str = "anytime", note: str = "") -> int:
        name = " ".join(str(name).split())
        if not name:
            raise ValueError("Task name cannot be empty.")
        if slot not in SLOTS:
            raise ValueError("Unknown time of day.")
        self.initialize()
        with self.connect() as conn:
            pos = conn.execute("SELECT COALESCE(MAX(position),0)+1 FROM tasks").fetchone()[0]
            cur = conn.execute(
                "INSERT INTO tasks(name,slot,note,active,position) VALUES(?,?,?,1,?)",
                (name, slot, note.strip(), pos),
            )
            return int(cur.lastrowid)

    def update_task(
        self,
        task_id: int,
        name: str,
        slot: str,
        note: str = "",
        active: int = 1,
        position: int | None = None,
    ) -> None:
        name = " ".join(str(name).split())
        if not name:
            raise ValueError("Task name cannot be empty.")
        if slot not in SLOTS:
            raise ValueError("Unknown time of day.")
        self.initialize()
        with self.connect() as conn:
            if position is None:
                position = conn.execute(
                    "SELECT position FROM tasks WHERE id=?", (task_id,)
                ).fetchone()[0]
            conn.execute(
                "UPDATE tasks SET name=?, slot=?, note=?, active=?, position=? WHERE id=?",
                (name, slot, note.strip(), int(bool(active)), position, task_id),
            )

    def delete_task(self, task_id: int) -> None:
        self.initialize()
        with self.connect() as conn:
            conn.execute("DELETE FROM checks WHERE task_id=?", (task_id,))
            conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))

    def move_task(self, task_id: int, direction: int) -> None:
        tasks = self.tasks(active_only=False)
        ids = [t["id"] for t in tasks]
        if task_id not in ids:
            return
        index = ids.index(task_id)
        target = index + direction
        if target < 0 or target >= len(ids):
            return
        ids[index], ids[target] = ids[target], ids[index]
        with self.connect() as conn:
            for position, ident in enumerate(ids):
                conn.execute("UPDATE tasks SET position=? WHERE id=?", (position, ident))

    def checked(self, day: str) -> set[int]:
        self.initialize()
        with self.connect() as conn:
            rows = conn.execute("SELECT task_id FROM checks WHERE day=?", (day,)).fetchall()
        return {row[0] for row in rows}

    def toggle(self, task_id: int, day: str) -> bool:
        self.initialize()
        checked = task_id in self.checked(day)
        with self.connect() as conn:
            if checked:
                conn.execute("DELETE FROM checks WHERE task_id=? AND day=?", (task_id, day))
            else:
                conn.execute(
                    "INSERT OR IGNORE INTO checks(task_id,day,done_at) VALUES(?,?,?)",
                    (task_id, day, date.today().isoformat()),
                )
        return not checked

    def set_done(self, task_id: int, day: str, done: bool) -> None:
        if done != (task_id in self.checked(day)):
            self.toggle(task_id, day)

    def history(self, days: int = 30) -> list[dict[str, Any]]:
        self.initialize()
        active = len(self.tasks())
        out = []
        for offset in range(days - 1, -1, -1):
            day = (date.today() - timedelta(days=offset)).isoformat()
            count = len(self.checked(day))
            out.append({"day": day, "done": count, "total": active, "full": active > 0 and count >= active})
        return out

    def streak(self) -> int:
        streak = 0
        for item in reversed(self.history(365)):
            if item["full"]:
                streak += 1
            elif item["day"] != date.today().isoformat():
                break
        return streak

    def export_rows(self) -> list[dict[str, Any]]:
        self.initialize()
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT c.day, t.name, t.slot, c.done_at "
                "FROM checks c JOIN tasks t ON t.id=c.task_id "
                "ORDER BY c.day, t.position"
            ).fetchall()
        return [dict(row) for row in rows]

    def reset_all(self) -> None:
        self.initialize()
        with self.connect() as conn:
            conn.execute("DELETE FROM checks")
            conn.execute("DELETE FROM tasks")
