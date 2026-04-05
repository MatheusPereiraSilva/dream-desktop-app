import sqlite3
import threading
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from core.models import Conversation, Message


class ConversationStore:
    """
    Session-scoped storage for conversations and messages.
    By default, conversations live only while the app instance is running.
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

    def save_conversation(self, conversation: Conversation) -> None:
        """
        Insert or update a conversation and its messages.
        """
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO conversations (
                        id, title, memory_opt_in, linked_memory_id, created_at, closed_at
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        conversation.id,
                        conversation.title,
                        int(conversation.memory_opt_in),
                        conversation.linked_memory_id,
                        conversation.created_at.isoformat(),
                        conversation.closed_at.isoformat() if conversation.closed_at else None,
                    )
                )

                conn.execute(
                    "DELETE FROM messages WHERE conversation_id = ?",
                    (conversation.id,)
                )

                for msg in conversation.messages:
                    conn.execute(
                        """
                        INSERT INTO messages (
                            conversation_id, role, content, timestamp
                        ) VALUES (?, ?, ?, ?)
                        """,
                        (
                            conversation.id,
                            msg.role,
                            msg.content,
                            msg.timestamp.isoformat(),
                        )
                    )

    def load_conversations(self) -> List[Conversation]:
        """
        Load all conversations with their messages.
        """
        conversations: dict[str, Conversation] = {}

        with self._lock:
            with self._connect() as conn:
                rows = conn.execute(
                    "SELECT * FROM conversations"
                ).fetchall()

                for row in rows:
                    (
                        conv_id,
                        title,
                        memory_opt_in,
                        linked_memory_id,
                        created_at,
                        closed_at,
                    ) = row

                    conversations[conv_id] = Conversation(
                        id=conv_id,
                        title=title,
                        memory_opt_in=bool(memory_opt_in),
                        linked_memory_id=linked_memory_id,
                        created_at=datetime.fromisoformat(created_at),
                        closed_at=datetime.fromisoformat(closed_at) if closed_at else None,
                    )

                msg_rows = conn.execute(
                    "SELECT conversation_id, role, content, timestamp FROM messages ORDER BY timestamp"
                ).fetchall()

                for conv_id, role, content, timestamp in msg_rows:
                    if conv_id in conversations:
                        conversations[conv_id].messages.append(
                            Message(
                                role=role,
                                content=content,
                                timestamp=datetime.fromisoformat(timestamp),
                            )
                        )

        return list(conversations.values())

    def delete_conversation(self, conversation_id: str) -> None:
        """
        Delete a conversation and all its messages.
        """
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    "DELETE FROM messages WHERE conversation_id = ?",
                    (conversation_id,)
                )
                conn.execute(
                    "DELETE FROM conversations WHERE id = ?",
                    (conversation_id,)
                )

    def clear_all(self) -> None:
        """
        Remove all conversations from the current session.
        """
        with self._lock:
            with self._connect() as conn:
                conn.execute("DELETE FROM messages")
                conn.execute("DELETE FROM conversations")

    def close(self) -> None:
        with self._lock:
            if self._connection is not None:
                self._connection.close()
                self._connection = None

    def _connect(self):
        if self._connection is not None:
            return self._connection

        if self.db_path is None:
            raise RuntimeError("Persistent conversation store requires a database path")

        return sqlite3.connect(self.db_path, check_same_thread=False)

    def _ensure_db(self) -> None:
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS conversations (
                        id TEXT PRIMARY KEY,
                        title TEXT NOT NULL,
                        memory_opt_in INTEGER NOT NULL,
                        linked_memory_id TEXT,
                        created_at TEXT NOT NULL,
                        closed_at TEXT
                    )
                    """
                )

                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        conversation_id TEXT NOT NULL,
                        role TEXT NOT NULL,
                        content TEXT NOT NULL,
                        timestamp TEXT NOT NULL
                    )
                    """
                )

    def _default_db_path(self) -> Path:
        """
        Default path inside the project workspace.
        """
        base = Path(__file__).resolve().parent.parent / "runtime_data" / "data" / "conversations"
        base.mkdir(parents=True, exist_ok=True)
        return base / "conversations.db"
