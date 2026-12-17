from __future__ import annotations

import os
from pathlib import Path


def home() -> Path:
    """Where DayMark keeps its database. Everything stays on this machine."""
    return Path(os.environ.get("DAYMARK_HOME", Path.home() / ".daymark")).expanduser()


def db_path() -> Path:
    return home() / "daymark.sqlite3"


def export_path() -> Path:
    return home() / "checklist.csv"


def font_scale() -> str:
    return os.environ.get("DAYMARK_FONT", "large")
