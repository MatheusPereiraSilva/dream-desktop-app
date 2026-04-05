import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from llm.base import LLMProvider


class LocalTransformersProvider(LLMProvider):
    """
    Stable conversational LLM provider using TinyLlama.
    """

    SYSTEM_PROMPT = (
        "Voce e um assistente inteligente e confiavel.\n"
        "Responda corretamente de acordo com a pergunta.\n\n"
        "- Se for uma pergunta matematica, responda com o calculo correto.\n"
        "- Se for uma pergunta factual, responda com uma explicacao curta.\n"
        "- Nao use sempre a mesma resposta.\n"
        "- Nao responda com 'O resultado e 1' sem motivo.\n"
        "- Se nao souber, diga que nao sabe.\n\n"
        "Responda apenas a ultima pergunta do usuario."
    )

    def __init__(
        self,
        model: str = "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
        max_new_tokens: int = 128,
        temperature: float = 0.4,
    ) -> None:
        self.model_name = model
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.dtype = torch.float16 if self.device == "cuda" else torch.float32

        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)

        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=self.dtype,
            device_map="auto" if self.device == "cuda" else None,
        )
        self.model.eval()

    def _build_prompt(
        self,
        history: list[tuple[str, str]],
        user_input: str,
    ) -> str:
        prompt = "<|system|>\n" + self.SYSTEM_PROMPT + "\n"

        for role, content in history:
            if role == "user":
                prompt += f"<|user|>\n{content}\n"
            elif role == "assistant":
                prompt += f"<|assistant|>\n{content}\n"

        prompt += f"<|user|>\n{user_input}\n<|assistant|>\n"
        return prompt

    def send(
        self,
        *,
        user_input: str,
        history: list[tuple[str, str]] | None = None,
    ) -> str:
        full_prompt = self._build_prompt(history or [], user_input)

        inputs = self.tokenizer(
            full_prompt,
            return_tensors="pt",
        )
        inputs = {k: v.to(self.model.device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=self.max_new_tokens,
                do_sample=False,
                eos_token_id=self.tokenizer.eos_token_id,
                pad_token_id=self.tokenizer.pad_token_id,
            )

        decoded = self.tokenizer.decode(
            outputs[0],
            skip_special_tokens=True,
        )
        text = decoded.split("<|assistant|>")[-1]

        cleaned_lines: list[str] = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue

            if line.startswith((
                "User:",
                "Assistant:",
                "<|user|>",
                "<|assistant|>",
                "<|system|>",
            )):
                continue

            cleaned_lines.append(line)

        if not cleaned_lines:
            return ""

        return cleaned_lines[-1].strip()
