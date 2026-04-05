from datetime import datetime
from typing import Optional, Dict
from dream.episodic_store import EpisodicStore
from storage.conversations import ConversationStore

class CleanupResult:
    """
    Result of a cleanup operation.
    """

    def __init__(
        self,
        expired_memories: int = 0,
        deleted_conversations: int = 0,
    ) -> None:
        self.expired_memories = expired_memories
        self.deleted_conversations = deleted_conversations

    def to_dict(self) -> Dict[str, int]:
        return {
            "expired_memories": self.expired_memories,
            "deleted_conversations": self.deleted_conversations,
        }


def cleanup_expired_memories(
    episodic_store: EpisodicStore,
    now: Optional[datetime] = None,
) -> int:
    """
    Remove expired episodic memories.
    Returns number of deleted memories.
    """
    return episodic_store.delete_expired(now)


def cleanup_old_conversations(
    conversation_store: ConversationStore,
    older_than: datetime,
) -> int:
    """
    Delete conversations older than a given datetime.
    Returns number of deleted conversations.
    """
    conversations = conversation_store.load_conversations()
    deleted = 0

    for conv in conversations:
        if conv.created_at < older_than:
            conversation_store.delete_conversation(conv.id)
            deleted += 1

    return deleted


def run_cleanup(
    episodic_store: EpisodicStore,
    conversation_store: Optional[ConversationStore] = None,
    *,
    cleanup_conversations: bool = False,
    conversations_older_than: Optional[datetime] = None,
    now: Optional[datetime] = None,
) -> CleanupResult:
    """
    Run all configured cleanup routines.
    """
    result = CleanupResult()

    # --- Memory cleanup ---
    result.expired_memories = cleanup_expired_memories(
        episodic_store=episodic_store,
        now=now,
    )

    # --- Conversation cleanup (optional) ---
    if cleanup_conversations and conversation_store and conversations_older_than:
        result.deleted_conversations = cleanup_old_conversations(
            conversation_store=conversation_store,
            older_than=conversations_older_than,
        )

    return result
