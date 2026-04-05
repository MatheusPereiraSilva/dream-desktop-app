import time
import unicodedata
from typing import Any, List
from core.conversation_manager import ConversationManager
from core.models import Conversation
from llm.base import LLMProvider
from dream.episodic_unit import EpisodicUnit
from dream.episodic_store import EpisodicStore
from dream.vector_index import VectorIndex
from dream.arm import AdaptiveRetentionMechanism
from dream.summarizer import Summarizer
from metrics import Metrics, MetricEvent, MetricEventType


class Orchestrator:
    """
    Central coordinator of the DREAM system.
    Decides how user input is processed using memory and/or LLM.
    """

    def __init__(
        self,
        llm_provider: LLMProvider,
        episodic_store: EpisodicStore,
        vector_index: VectorIndex,
        arm: AdaptiveRetentionMechanism,
        summarizer: Summarizer,
        metrics: Metrics,
        conversation_manager: ConversationManager,
    ) -> None:
        self.llm = llm_provider
        self.episodic_store = episodic_store
        self.vector_index = vector_index
        self.arm = arm
        self.summarizer = summarizer
        self.metrics = metrics
        self.conversation_manager = conversation_manager
        self.last_response_metadata: dict[str, Any] = {
            "used_memory": False,
            "memory_only": False,
            "memory_hits": 0,
        }
        self._last_memory_direct_match = False

    def handle_user_message(self, user_input: str) -> str:
        conversation = self._ensure_active_conversation()
        transient_memory = self._build_transient_memory_candidate(conversation)
        self.conversation_manager.add_message("user", user_input)

        memories = self._retrieve_memories(
            user_input,
            transient_memory=transient_memory,
        )
        self.last_response_metadata = {
            "used_memory": bool(memories),
            "memory_only": False,
            "memory_hits": len(memories),
        }

        if memories and self._can_answer_from_memory(memories, user_input):
            response = self._answer_from_memory(memories)
            self.last_response_metadata["memory_only"] = True
            self.metrics.handle_event(
                MetricEvent(MetricEventType.MEMORY_ONLY_RESPONSE)
            )
        else:
            response = self._call_llm(user_input, memories)

        self.conversation_manager.add_message("assistant", response)
        return response

    def close_conversation(self) -> None:
        """
        Close active conversation and persist memory if opted-in.
        """
        conversation = self.conversation_manager.close_active_conversation()
        if not conversation:
            return

        self.metrics.handle_event(
            MetricEvent(MetricEventType.CONVERSATION_CLOSED)
        )

        if conversation.memory_opt_in and conversation.messages:
            self._create_episodic_memory(conversation)

    def get_last_response_metadata(self) -> dict[str, Any]:
        return dict(self.last_response_metadata)

    def build_memory_candidate(
        self,
        conversation: Conversation,
    ) -> EpisodicUnit | None:
        episodic_unit = self.summarizer.summarize(conversation)
        if not episodic_unit.summary:
            return None
        if conversation.linked_memory_id:
            episodic_unit.id = conversation.linked_memory_id
        return episodic_unit

    def persist_memory(self, episodic_unit: EpisodicUnit) -> None:
        self.arm.initialize(episodic_unit)
        self.episodic_store.save(episodic_unit)
        self.vector_index.add(episodic_unit)

        self.metrics.handle_event(
            MetricEvent(MetricEventType.EPISODIC_UNIT_CREATED)
        )

    def _ensure_active_conversation(self) -> Conversation:
        conversation = self.conversation_manager.get_active_conversation()
        if conversation:
            return conversation

        self.metrics.handle_event(
            MetricEvent(MetricEventType.CONVERSATION_STARTED)
        )
        return self.conversation_manager.start_new_conversation()

    def _retrieve_memories(
        self,
        query: str,
        *,
        transient_memory: EpisodicUnit | None = None,
    ) -> List[EpisodicUnit]:
        self._last_memory_direct_match = False
        topic_match = self._find_memory_by_topic(query, transient_memory)
        if topic_match is not None:
            self._last_memory_direct_match = self._is_explicit_topic_request(
                query,
                topic_match,
            )
            self._register_memory_read(topic_match)
            return [topic_match]

        episodic_units = self.vector_index.search(query)
        valid_units: List[EpisodicUnit] = []

        for eu in episodic_units:
            if self.arm.is_valid(eu) and self._memory_is_relevant_to_query(query, eu):
                valid_units.append(eu)
                self._register_memory_read(eu)

        return valid_units[:1]

    def _can_answer_from_memory(
        self,
        memories: List[EpisodicUnit],
        user_input: str,
    ) -> bool:
        return len(memories) > 0 and self._last_memory_direct_match

    def _answer_from_memory(self, memories: List[EpisodicUnit]) -> str:
        blocks = []
        for memory in memories:
            topic_line = f"Topic: {memory.topic}\n" if memory.topic else ""
            blocks.append(f"{topic_line}{memory.summary}".strip())

        return "I remember:\n" + "\n\n".join(blocks)

    def _call_llm(
        self,
        user_input: str,
        memories: list[EpisodicUnit],
    ) -> str:
        history = self.conversation_manager.get_llm_history()
        enriched_input = self._build_llm_input(user_input, memories)

        start = time.time()
        try:
            response = self.llm.send(
                user_input=enriched_input,
                history=history,
            )
        except Exception:
            self.metrics.handle_event(
                MetricEvent(event_type=MetricEventType.LLM_FAILURE)
            )
            raise

        self.metrics.handle_event(
            MetricEvent(
                event_type=MetricEventType.LLM_CALL,
                data={"latency": time.time() - start},
            )
        )
        return response

    def _build_llm_input(
        self,
        user_input: str,
        memories: list[EpisodicUnit],
    ) -> str:
        if not memories:
            return user_input

        memory_block = "\n".join(
            (
                f"- Topic: {memory.topic}\n"
                f"  Remembered facts: {memory.summary}"
            ) if memory.topic else f"- Remembered facts: {memory.summary}"
            for memory in memories
        )
        return (
            "Use the remembered facts below before answering the user.\n"
            "Rules:\n"
            "- Treat the remembered facts as the source of truth for this answer.\n"
            "- Do not invent preferences, foods, names, or other details.\n"
            "- If the memories do not answer the question, say you do not know.\n"
            "- Prefer quoting or closely paraphrasing the remembered facts.\n\n"
            "Relevant memories:\n"
            f"{memory_block}\n\n"
            f"User message: {user_input}"
        )

    def _create_episodic_memory(self, conversation: Conversation) -> None:
        episodic_unit = self.build_memory_candidate(conversation)
        if episodic_unit is None:
            return
        self.persist_memory(episodic_unit)

    def _build_transient_memory_candidate(
        self,
        conversation: Conversation | None,
    ) -> EpisodicUnit | None:
        if (
            conversation is None
            or not conversation.memory_opt_in
            or not conversation.messages
        ):
            return None

        return self.build_memory_candidate(conversation)

    def _find_memory_by_topic(
        self,
        query: str,
        transient_memory: EpisodicUnit | None = None,
    ) -> EpisodicUnit | None:
        candidates = list(self.episodic_store.list_all())
        if transient_memory is not None:
            candidates = [
                memory for memory in candidates
                if memory.id != transient_memory.id
            ]
            candidates.append(transient_memory)

        query_tokens = self._normalize_tokens(query)
        normalized_query = self._normalize_text(query)
        if not query_tokens:
            return None

        scored: list[tuple[int, EpisodicUnit]] = []
        for memory in candidates:
            normalized_topic = self._normalize_text(memory.topic or "")
            normalized_summary = self._normalize_text(memory.summary)
            haystack = " ".join(
                part for part in [memory.topic or "", memory.summary]
                if part
            )
            haystack_tokens = self._normalize_tokens(haystack)
            if not haystack_tokens:
                continue

            score = len(query_tokens & haystack_tokens)
            score += self._fuzzy_token_overlap(query_tokens, haystack_tokens)
            if normalized_topic:
                if normalized_query == normalized_topic:
                    score += 100
                if normalized_topic in normalized_query:
                    score += 10
                elif normalized_query in normalized_topic:
                    score += 8

                topic_tokens = self._normalize_tokens(memory.topic)
                if topic_tokens and topic_tokens <= query_tokens:
                    score += len(topic_tokens) + 2

            if normalized_query and normalized_query in normalized_summary:
                score += 4

            if score > 0:
                scored.append((score, memory))

        if not scored:
            return None

        scored.sort(key=lambda item: item[0], reverse=True)
        return scored[0][1]

    def _is_explicit_topic_request(
        self,
        query: str,
        memory: EpisodicUnit,
    ) -> bool:
        normalized_query = self._normalize_text(query)
        normalized_topic = self._normalize_text(memory.topic or "")
        if not normalized_query or not normalized_topic:
            return False

        if normalized_query == normalized_topic:
            return True

        topic_tokens = self._normalize_tokens(memory.topic or "")
        content_tokens = self._content_tokens(query)
        if not topic_tokens or not content_tokens:
            return False

        return content_tokens <= topic_tokens

    def _memory_is_relevant_to_query(
        self,
        query: str,
        memory: EpisodicUnit,
    ) -> bool:
        query_tokens = self._normalize_tokens(query)
        if not query_tokens:
            return False

        haystack_tokens = self._normalize_tokens(
            " ".join(part for part in [memory.topic or "", memory.summary] if part)
        )
        if not haystack_tokens:
            return False

        direct_overlap = len(query_tokens & haystack_tokens)
        if direct_overlap > 0:
            return True

        return self._fuzzy_token_overlap(query_tokens, haystack_tokens) >= 2

    def _normalize_tokens(self, text: str) -> set[str]:
        stopwords = self._stopwords()
        return {
            token
            for token in self._normalize_text(text).split()
            if len(token) > 2 and token not in stopwords
        }

    def _content_tokens(self, text: str) -> set[str]:
        return self._normalize_tokens(text)

    def _stopwords(self) -> set[str]:
        return {
            "sobre", "tema", "topico", "topicos", "memoria", "lembrar",
            "lembra", "quero", "falar", "conversa", "assunto", "meu",
            "minha", "seu", "sua", "com", "para", "isso", "essa",
            "esse", "dos", "das", "uma", "uns", "umas", "que", "por",
            "ola", "oi", "eai", "opa", "hey", "hello", "hi",
        }

    def _register_memory_read(self, episodic_unit: EpisodicUnit) -> None:
        self.arm.register_visit(episodic_unit)
        self.metrics.handle_event(
            MetricEvent(MetricEventType.MEMORY_READ)
        )
        self.metrics.handle_event(
            MetricEvent(MetricEventType.EPISODIC_UNIT_REUSED)
        )

    def _fuzzy_token_overlap(
        self,
        query_tokens: set[str],
        haystack_tokens: set[str],
    ) -> int:
        score = 0
        for query_token in query_tokens:
            for haystack_token in haystack_tokens:
                if query_token == haystack_token:
                    continue
                if query_token.startswith(haystack_token) or haystack_token.startswith(query_token):
                    score += 2
                elif len(query_token) > 4 and len(haystack_token) > 4:
                    if query_token[:4] == haystack_token[:4]:
                        score += 1
        return score

    def _normalize_text(self, text: str) -> str:
        normalized = unicodedata.normalize("NFKD", text)
        normalized = "".join(
            char for char in normalized
            if not unicodedata.combining(char)
        )
        cleaned = []
        for char in normalized.lower():
            cleaned.append(char if char.isalnum() or char.isspace() else " ")
        return " ".join("".join(cleaned).split())
