from huggingface_hub import InferenceClient
from llm.base import LLMProvider, render_history_prompt

class HuggingFaceLLMProvider(LLMProvider):
    """
    Hugging Face Inference API provider.
    """

    def __init__(
        self,
        api_key: str,
        model: str,
        max_new_tokens: int = 512,
        temperature: float = 0.2,
        timeout: int = 60,
    ) -> None:
        if not api_key:
            raise ValueError("Hugging Face API key is required")

        self.model = model
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature

        self.client = InferenceClient(
            model=model,
            token=api_key,
            timeout=timeout,
        )

    def send(
        self,
        *,
        user_input: str,
        history: list[tuple[str, str]] | None = None,
    ) -> str:
        """
        Send a prompt to Hugging Face Inference API and return the generated text.
        """
        prompt = render_history_prompt(
            user_input=user_input,
            history=history,
        )

        try:
            response = self.client.text_generation(
                prompt=prompt,
                max_new_tokens=self.max_new_tokens,
                temperature=self.temperature,
                do_sample=self.temperature > 0,
            )

            # HF may return a string or an object depending on backend
            if isinstance(response, str):
                return response.strip()

            # Fallback for structured responses
            if hasattr(response, "generated_text"):
                return response.generated_text.strip()

            return str(response).strip()

        except Exception as e:
            # Let orchestrator handle failures and metrics
            raise RuntimeError(f"Hugging Face inference failed: {e}") from e
