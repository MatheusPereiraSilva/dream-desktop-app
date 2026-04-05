import json
import sqlite3
import threading
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from dream.episodic_unit import EpisodicUnit


class EpisodicStore:
    """
    Session-scoped storage for episodic memories.
    By default, memories live only while the app instance is running.
    """

    def __init__(
        self,
        db_path: Optional[Path] = None,
        *,
        session_only: bool = True,
    ) -> None:
        self.session_only = session_only
        self.db_path = db_path
        self._connection: sqlite3.Connection | None = None
        self._lock = threading.RLock()

        if self.session_only:
            default_snapshot = self._default_db_path()
            if default_snapshot.exists():
                default_snapshot.unlink()
            self._connection = sqlite3.connect(
                ":memory:",
                check_same_thread=False,
            )
        else:
            self.db_path = self.db_path or self._default_db_path()

        self._ensure_db()

    def save(self, episodic_unit: EpisodicUnit) -> None:
        """
        Save or update an episodic unit.
        """
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO episodic_units (
                        id, summary, embedding, topic,
                        created_at, expires_at, visits, importance_score
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        episodic_unit.id,
                        episodic_unit.summary,
                        json.dumps(episodic_unit.embedding),
                        episodic_unit.topic,
                        episodic_unit.created_at.isoformat(),
                        episodic_unit.expires_at.isoformat() if episodic_unit.expires_at else None,
                        episodic_unit.visits,
                        episodic_unit.importance_score,
                    )
                )

    def get(self, episodic_unit_id: str) -> Optional[EpisodicUnit]:
        """
        Retrieve an episodic unit by ID.
        """
        with self._lock:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT * FROM episodic_units WHERE id = ?",
                    (episodic_unit_id,)
                ).fetchone()

        return self._row_to_episodic_unit(row) if row else None

    def list_all(self) -> List[EpisodicUnit]:
        """
        List all episodic units.
        """
        with self._lock:
            with self._connect() as conn:
                rows = conn.execute(
                    "SELECT * FROM episodic_units"
                ).fetchall()

        return [self._row_to_episodic_unit(r) for r in rows]

    def delete_expired(self, now: Optional[datetime] = None) -> int:
        """
        Delete expired episodic units.
        Returns number of deleted rows.
        """
        now = now or datetime.utcnow().isoformat()

        with self._lock:
            with self._connect() as conn:
                cur = conn.execute(
                    """
                    DELETE FROM episodic_units
                    WHERE expires_at IS NOT NULL
                      AND expires_at <= ?
                    """,
                    (now,)
                )
                return cur.rowcount

    def clear_all(self) -> None:
        """
        Remove all episodic memories from the current session.
        """
        with self._lock:
            with self._connect() as conn:
                conn.execute("DELETE FROM episodic_units")

    def close(self) -> None:
        with self._lock:
            if self._connection is not None:
                self._connection.close()
                self._connection = None

    def _connect(self):
        if self._connection is not None:
            return self._connection

        if self.db_path is None:
            raise RuntimeError("Persistent episodic store requires a database path")

        return sqlite3.connect(self.db_path, check_same_thread=False)

    def _ensure_db(self) -> None:
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS episodic_units (
                        id TEXT PRIMARY KEY,
                        summary TEXT NOT NULL,
                        embedding TEXT,
                        topic TEXT,
                        created_at TEXT NOT NULL,
                        expires_at TEXT,
                        visits INTEGER NOT NULL,
                        importance_score REAL
                    )
                    """
                )

    def _row_to_episodic_unit(self, row) -> EpisodicUnit:
        (
            id_,
            summary,
            embedding,
            topic,
            created_at,
            expires_at,
            visits,
            importance_score,
        ) = row

        return EpisodicUnit(
            id=id_,
            summary=summary,
            embedding=json.loads(embedding) if embedding else None,
            topic=topic,
            created_at=datetime.fromisoformat(created_at),
            expires_at=datetime.fromisoformat(expires_at) if expires_at else None,
            visits=visits,
            importance_score=importance_score,
        )

    def _default_db_path(self) -> Path:
        """
        Default path inside the project workspace.
        """
        base = Path(__file__).resolve().parent.parent / "runtime_data" / "data" / "memory"
        base.mkdir(parents=True, exist_ok=True)
        return base / "episodic.db"
