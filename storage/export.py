import json
from pathlib import Path
from typing import Optional, List, Dict, Any
from dream.episodic_store import EpisodicStore
from storage.conversations import ConversationStore

# =========================
# Episodic memory export
# =========================

def export_episodic_memories(
    episodic_store: EpisodicStore,
    output_file: Path,
) -> None:
    """
    Export all episodic memories to a JSON file.
    """
    memories = episodic_store.list_all()

    data: List[Dict[str, Any]] = []

    for m in memories:
        data.append({
            "id": m.id,
            "summary": m.summary,
            "topic": m.topic,
            "created_at": m.created_at.isoformat(),
            "expires_at": m.expires_at.isoformat() if m.expires_at else None,
            "visits": m.visits,
            "importance_score": m.importance_score,
        })

    _write_json(output_file, data)


# =========================
# Conversation export
# =========================

def export_conversations(
    conversation_store: ConversationStore,
    output_file: Path,
) -> None:
    """
    Export all conversations and messages to a JSON file.
    """
    conversations = conversation_store.load_conversations()

    data: List[Dict[str, Any]] = []

    for conv in conversations:
        data.append({
            "id": conv.id,
            "title": conv.title,
            "memory_opt_in": conv.memory_opt_in,
            "created_at": conv.created_at.isoformat(),
            "closed_at": conv.closed_at.isoformat() if conv.closed_at else None,
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                }
                for msg in conv.messages
            ],
        })

    _write_json(output_file, data)


# =========================
# Helpers
# =========================

def _write_json(path: Path, data: Any) -> None:
    """
    Write data to a JSON file, ensuring parent directory exists.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
