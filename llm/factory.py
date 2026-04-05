from llm.base import LLMProvider
from llm.mock_provider import MockLLMProvider


def get_llm_provider(
    *,
    provider_name: str,
    api_key: str | None = None,
    model: str | None = None,
    base_url: str | None = None,
) -> LLMProvider:
    provider_name = provider_name.lower()

    if provider_name == "mock":
        return MockLLMProvider()

    if provider_name == "local":
        from llm.local_transformers_provider import LocalTransformersProvider

        return LocalTransformersProvider(
            model=model or "microsoft/phi-2"
        )

    if provider_name == "ollama":
        from llm.ollama_provider import OllamaLLMProvider

        return OllamaLLMProvider(
            model=model or "qwen2.5:1.5b",
            base_url=base_url or "http://127.0.0.1:11434",
        )

    if provider_name == "openai":
        from llm.openai_provider import OpenAILLMProvider

        return OpenAILLMProvider(
            api_key=api_key or "",
            model=model or "gpt-4o-mini",
        )

    if provider_name == "huggingface":
        from llm.huggingface_provider import HuggingFaceLLMProvider

        return HuggingFaceLLMProvider(
            api_key=api_key or "",
            model=model or "meta-llama/Llama-3-8B-Instruct",
        )

    raise ValueError(f"Unknown LLM provider: {provider_name}")
