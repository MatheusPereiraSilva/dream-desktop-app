import sqlite3
from typing import Callable, Dict

Migration = Callable[[sqlite3.Connection], None]


class MigrationManager:
    """
    Manages database schema migrations.
    """

    def __init__(self, connection: sqlite3.Connection) -> None:
        self.conn = connection
        self._ensure_version_table()

        # Ordered migrations
        self.migrations: Dict[int, Migration] = {
            1: self._migration_v1,
            # 2: self._migration_v2,  # future
        }

    # =========================
    # Public API
    # =========================

    def migrate(self) -> int:
        """
        Apply pending migrations.
        Returns the final schema version.
        """
        current_version = self._get_current_version()
        target_version = max(self.migrations.keys(), default=current_version)

        for version in range(current_version + 1, target_version + 1):
            migration = self.migrations.get(version)
            if migration:
                migration(self.conn)
                self._set_current_version(version)

        return self._get_current_version()

    # =========================
    # Internal helpers
    # =========================

    def _ensure_version_table(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_version (
                version INTEGER NOT NULL
            )
            """
        )

        # Ensure one row exists
        row = self.conn.execute(
            "SELECT COUNT(*) FROM schema_version"
        ).fetchone()

        if row[0] == 0:
            self.conn.execute(
                "INSERT INTO schema_version (version) VALUES (0)"
            )
            self.conn.commit()

    def _get_current_version(self) -> int:
        row = self.conn.execute(
            "SELECT version FROM schema_version LIMIT 1"
        ).fetchone()
        return int(row[0])

    def _set_current_version(self, version: int) -> None:
        self.conn.execute(
            "UPDATE schema_version SET version = ?",
            (version,)
        )
        self.conn.commit()

    # =========================
    # Migrations
    # =========================

    def _migration_v1(self, conn: sqlite3.Connection) -> None:
        """
        Initial schema version.
        Currently a no-op, as tables are created by stores.
        """
        # Intentionally empty
        pass
