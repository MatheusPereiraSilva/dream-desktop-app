from abc import ABC, abstractmethod


def render_history_prompt(
    *,
    user_input: str,
    history: list[tuple[str, str]] | None = None,
) -> str:
    """
    Render chat history as a plain-text prompt for prompt-only backends.
    """
    lines: list[str] = []

    for role, content in history or []:
        label = "User" if role == "user" else "Assistant"
        lines.append(f"{label}: {content}")

    lines.append(f"User: {user_input}")
    lines.append("Assistant:")
    return "\n".join(lines)


class LLMProvider(ABC):
    """
    Abstract base class for all LLM providers.
    """

    @abstractmethod
    def send(
        self,
        *,
        user_input: str,
        history: list[tuple[str, str]] | None = None,
    ) -> str:
        """
        Send the current user input and optional chat history to the model.
        """
        raise NotImplementedError
