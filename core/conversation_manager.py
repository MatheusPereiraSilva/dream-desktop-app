from typing import List, Optional, Dict
from datetime import datetime
import uuid
from storage.conversations import ConversationStore
from core.models import Conversation, Message


class ConversationManager:
    """
    Central authority for managing conversations.
    Handles lifecycle, persistence, and active state.
    """

    def __init__(self, store: Optional[ConversationStore] = None) -> None:
        self.store = store or ConversationStore()

        self._conversations: Dict[str, Conversation] = {}
        self._active_conversation_id: Optional[str] = None

        self._load_from_store()

    def _load_from_store(self) -> None:
        """
        Load persisted conversations on startup.
        """
        conversations = self.store.load_conversations()
        for conv in conversations:
            self._conversations[conv.id] = conv

        if conversations:
            last = max(conversations, key=lambda c: c.created_at)
            if not last.is_closed:
                self._active_conversation_id = last.id

    def start_new_conversation(self, title: Optional[str] = None) -> Conversation:
        """
        Create and activate a new conversation.
        """
        conversation_id = str(uuid.uuid4())
        conversation = Conversation(
            id=conversation_id,
            title=title or "New Conversation",
        )

        self._conversations[conversation_id] = conversation
        self._active_conversation_id = conversation_id

        self.store.save_conversation(conversation)
        return conversation

    def close_active_conversation(self) -> Optional[Conversation]:
        """
        Close the currently active conversation.
        """
        conversation = self.get_active_conversation()
        if not conversation:
            return None

        conversation.closed_at = datetime.utcnow()
        self._active_conversation_id = None

        self.store.save_conversation(conversation)
        return conversation

    def set_active_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """
        Set an existing conversation as active.
        """
        conversation = self._conversations.get(conversation_id)
        if not conversation:
            return None

        if conversation.is_closed:
            conversation.closed_at = None
            self.store.save_conversation(conversation)

        self._active_conversation_id = conversation_id
        return conversation

    def delete_conversation(self, conversation_id: str) -> None:
        """
        Delete a conversation permanently.
        """
        if conversation_id == self._active_conversation_id:
            self._active_conversation_id = None

        self._conversations.pop(conversation_id, None)
        self.store.delete_conversation(conversation_id)

    def add_message(self, role: str, content: str) -> None:
        """
        Add a message to the active conversation.
        """
        conversation = self.get_active_conversation()
        if not conversation:
            raise RuntimeError("No active conversation")

        conversation.messages.append(
            Message(role=role, content=content)
        )

        self.store.save_conversation(conversation)

    def set_memory_opt_in(self, enabled: bool) -> None:
        """
        Enable or disable memory saving for the active conversation.
        """
        conversation = self.get_active_conversation()
        if not conversation:
            raise RuntimeError("No active conversation")

        conversation.memory_opt_in = enabled
        self.store.save_conversation(conversation)

    def get_active_conversation(self) -> Optional[Conversation]:
        if not self._active_conversation_id:
            return None
        return self._conversations.get(self._active_conversation_id)

    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        return self._conversations.get(conversation_id)

    def list_conversations(self) -> List[Conversation]:
        """
        List all conversations sorted by creation time.
        """
        return sorted(
            self._conversations.values(),
            key=lambda c: c.created_at,
            reverse=True,
        )

    def get_formatted_history(self) -> list[tuple[str, str]]:
        conversation = self.get_active_conversation()
        if not conversation:
            return []

        return [
            (msg.role, msg.content)
            for msg in conversation.messages
        ]

    def get_llm_history(self, max_messages: int = 6) -> list[tuple[str, str]]:
        """
        Return the latest user/assistant turns for LLM consumption.
        """
        conversation = self.get_active_conversation()
        if not conversation:
            return []

        history = [
            (msg.role, msg.content)
            for msg in conversation.messages
            if msg.role in ("user", "assistant")
        ]
        return history[-max_messages:]
