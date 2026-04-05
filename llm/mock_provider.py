import time
from llm.base import LLMProvider

class MockLLMProvider(LLMProvider):
    """
    Mock LLM provider for testing and development.
    Returns deterministic, predictable responses.
    """

    def __init__(self, simulated_latency: float = 0.1) -> None:
        self.simulated_latency = simulated_latency

    def send(
        self,
        *,
        user_input: str,
        history: list[tuple[str, str]] | None = None,
    ) -> str:
        """
        Simulate an LLM response.
        """
        time.sleep(self.simulated_latency)
        prompt_preview = user_input.strip().splitlines()[-1][:120]

        return (
            "[MOCK RESPONSE]\n"
            "This is a simulated LLM response.\n\n"
            f"Last input:\n{prompt_preview}"
        )
