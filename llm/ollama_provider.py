import json
from urllib import error, request

from llm.base import LLMProvider


class OllamaLLMProvider(LLMProvider):
    """
    Local Ollama provider for open-source models running on the user's machine.
    """

    SYSTEM_PROMPT = (
        "You are a helpful assistant embedded in the DREAM memory architecture.\n"
        "Answer the user's latest message clearly and briefly.\n"
        "If relevant memories are provided, use them before answering."
    )

    def __init__(
        self,
        *,
        model: str = "qwen2.5:1.5b",
        base_url: str = "http://127.0.0.1:11434",
        temperature: float = 0.2,
        max_tokens: int = 512,
        timeout: int = 120,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout

    def send(
        self,
        *,
        user_input: str,
        history: list[tuple[str, str]] | None = None,
    ) -> str:
        messages = [{"role": "system", "content": self.SYSTEM_PROMPT}]
        for role, content in history or []:
            messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": user_input})

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
            },
        }

        endpoint = f"{self.base_url}/api/chat"
        body = json.dumps(payload).encode("utf-8")
        http_request = request.Request(
            endpoint,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with request.urlopen(http_request, timeout=self.timeout) as response:
                raw_response = response.read().decode("utf-8")
        except error.HTTPError as exc:
            details = exc.read().decode("utf-8", errors="ignore").strip()
            raise RuntimeError(
                f"Ollama request failed ({exc.code}): {details or exc.reason}"
            ) from exc
        except OSError as exc:
            raise RuntimeError(
                "Could not connect to Ollama. Start Ollama and make sure the server "
                f"is available at {self.base_url}."
            ) from exc

        try:
            parsed = json.loads(raw_response)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Ollama returned invalid JSON: {raw_response[:200]}"
            ) from exc

        content = (
            parsed.get("message", {}).get("content")
            or parsed.get("response")
            or ""
        ).strip()
        if not content:
            raise RuntimeError("Ollama returned an empty response.")

        return content
