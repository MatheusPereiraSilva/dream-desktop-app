import sqlite3
from pathlib import Path
from typing import Optional

class Database:
    """
    Shared SQLite database helper.
    Responsible only for connection management.
    """

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._ensure_directory()

    def connect(self) -> sqlite3.Connection:
        """
        Create and return a SQLite connection.
        """
        return sqlite3.connect(self.db_path)

    # =========================
    # Internal helpers
    # =========================

    def _ensure_directory(self) -> None:
        """
        Ensure that the parent directory of the database exists.
        """
        self.db_path.parent.mkdir(parents=True, exist_ok=True)


# =========================
# Convenience helpers
# =========================

def default_database(path: Optional[Path] = None) -> Database:
    """
    Create a Database instance with a default base path.

    Default: ~/.dream_app/data/database.db
    """
    if path is None:
        path = Path(__file__).resolve().parent.parent / "runtime_data" / "data" / "database.db"

    return Database(path)
