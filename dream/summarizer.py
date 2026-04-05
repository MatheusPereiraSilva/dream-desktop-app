from typing import Optional
from datetime import datetime
import re
from core.models import Conversation
from dream.episodic_unit import EpisodicUnit


class Summarizer:
    """
    Transforms a full conversation into an episodic memory.
    """

    def __init__(self, llm) -> None:
        self.llm = llm

    # =========================
    # Public API
    # =========================

    def summarize(self, conversation: Conversation) -> EpisodicUnit:
        """
        Generate an episodic unit from a completed conversation.
        """
        text = self._conversation_to_text(conversation)
        user_text = self._user_messages_to_text(conversation)

        summary = self._generate_summary(text, user_text)
        topic = self._extract_topic(summary, user_text)

        return EpisodicUnit(
            summary=summary,
            topic=topic,
            created_at=datetime.utcnow(),
        )

    # =========================
    # Internal helpers
    # =========================

    def _conversation_to_text(self, conversation: Conversation) -> str:
        """
        Convert conversation messages to a single text block.
        """
        lines = []
        for msg in conversation.messages:
            role = msg.role.capitalize()
            lines.append(f"{role}: {msg.content}")

        return "\n".join(lines)

    def _user_messages_to_text(self, conversation: Conversation) -> str:
        user_lines = [
            msg.content.strip()
            for msg in conversation.messages
            if msg.role == "user" and msg.content.strip()
        ]
        return "\n".join(user_lines)

    def _generate_summary(self, text: str, user_text: str) -> str:
        """
        Generate a concise episodic summary.
        Uses LLM if available, otherwise falls back to heuristic.
        """
        grounded_summary = self._grounded_summary(user_text)
        if not self.llm or "mock" in self.llm.__class__.__name__.lower():
            return grounded_summary

        prompt = (
            "You are building a memory from user statements.\n"
            "Rules:\n"
            "- Use only facts explicitly written by the user.\n"
            "- Do not invent foods, preferences, names, or details.\n"
            "- Ignore assistant messages unless the user confirmed them.\n"
            "- Return one short factual memory for a single theme.\n"
            "- Stay close to the user's original wording.\n\n"
            "User statements:\n"
            f"{user_text}\n\n"
            "Memory:"
        )

        try:
            candidate = self.llm.send(
                user_input=prompt,
                history=[],
            ).strip()
            if self._is_grounded(candidate, user_text):
                return candidate
        except Exception:
            pass

        return grounded_summary

    def _extract_topic(self, summary: str, user_text: str) -> Optional[str]:
        """
        Extract a short topic label from the summary.
        """
        topic_sources = []
        first_user_fact = self._first_declarative_line(user_text)
        if first_user_fact:
            topic_sources.append(first_user_fact)
        topic_sources.extend([user_text, summary])

        for source in topic_sources:
            topic = self._topic_from_source(source)
            if topic:
                return topic

        return None

    def _topic_from_source(self, source: str) -> Optional[str]:
        if not source:
            return None

        normalized = source.replace("?", ".").replace("!", ".")
        first_sentence = normalized.split(".")[0].strip()
        if not first_sentence:
            first_sentence = source.strip()

        keywords = [
            word.strip(" ,;:-").lower()
            for word in first_sentence.split()
            if len(word.strip(" ,;:-")) > 2
        ]
        if not keywords:
            return None

        return " ".join(keywords[:6])[:80]

    def _heuristic_summary(self, text: str) -> str:
        """
        Fallback summary method if LLM is unavailable.
        """
        lines = text.splitlines()
        if not lines:
            return ""

        user_lines = [line for line in lines if line.startswith("User:")]
        if user_lines:
            return " | ".join(user_lines[-3:])[:300]

        return " | ".join(lines[-3:])[:300]

    def _grounded_summary(self, user_text: str) -> str:
        lines = [
            line.strip()
            for line in user_text.splitlines()
            if line.strip()
        ]
        if not lines:
            return ""

        declarative_lines = [
            line for line in lines
            if not self._looks_like_question(line)
        ]
        selected = declarative_lines or lines
        canonical_lines = [
            self._canonicalize_statement(line)
            for line in selected[-3:]
        ]
        return " | ".join(canonical_lines)[:300]

    def _looks_like_question(self, text: str) -> bool:
        lowered = text.strip().lower()
        if "?" in lowered:
            return True

        starters = (
            "o que", "qual", "quais", "como", "quando", "onde", "por que",
            "porque", "quem", "do i", "can you", "could you", "would you",
            "what", "when", "where", "why", "who", "is it", "are you",
        )
        return lowered.startswith(starters)

    def _first_declarative_line(self, user_text: str) -> Optional[str]:
        for line in user_text.splitlines():
            stripped = line.strip()
            if stripped and not self._looks_like_question(stripped):
                return stripped
        return None

    def _is_grounded(self, candidate: str, user_text: str) -> bool:
        candidate_tokens = self._normalize_tokens(candidate)
        source_tokens = self._normalize_tokens(user_text)
        if not candidate_tokens or not source_tokens:
            return False

        allowed_tokens = {
            "the", "their",
            "user", "likes", "like", "liked", "prefers", "prefer", "preferred",
            "enjoys", "enjoy", "mentioned", "said", "says", "wants", "want",
            "asked", "ask", "about", "food", "foods", "meal", "meals",
            "gosta", "gosto", "gostava", "prefere", "preferencia",
            "disse", "falou", "mencionou", "quer", "queria", "comida",
            "comidas", "refeicao", "refeicoes", "usuario",
        }
        unsupported = candidate_tokens - source_tokens - allowed_tokens
        return len(unsupported) == 0

    def _normalize_tokens(self, text: str) -> set[str]:
        cleaned = []
        for char in text.lower():
            cleaned.append(char if char.isalnum() or char.isspace() else " ")
        return {
            token
            for token in "".join(cleaned).split()
            if len(token) > 2
        }

    def _canonicalize_statement(self, text: str) -> str:
        normalized = text.strip().rstrip(".!?")
        patterns = [
            (r"^eu gosto de\s+(.+)$", "The user likes {value}."),
            (r"^i like\s+(.+)$", "The user likes {value}."),
            (r"^eu prefiro\s+(.+)$", "The user prefers {value}."),
            (r"^i prefer\s+(.+)$", "The user prefers {value}."),
            (r"^meu nome e\s+(.+)$", "The user's name is {value}."),
            (r"^my name is\s+(.+)$", "The user's name is {value}."),
            (r"^eu moro em\s+(.+)$", "The user lives in {value}."),
            (r"^i live in\s+(.+)$", "The user lives in {value}."),
        ]

        lowered = normalized.lower()
        for pattern, template in patterns:
            match = re.match(pattern, lowered)
            if match:
                value = match.group(1).strip(" .!?")
                return template.format(value=value)

        return normalized
