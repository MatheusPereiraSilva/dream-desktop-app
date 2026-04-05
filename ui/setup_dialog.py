from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QPushButton,
    QMessageBox,
)
from PySide6.QtCore import Qt
from core.state import AppState


class SetupDialog(QDialog):
    """
    Initial setup dialog asking for user name and LLM provider.
    """

    def __init__(self, *, state: AppState, parent=None) -> None:
        super().__init__(parent)

        self.state = state

        self.setWindowTitle("DREAM Setup")
        self.setModal(True)
        self.setFixedWidth(400)

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("How should I call you?")
        form.addRow("Your name:", self.name_input)

        self.provider_select = QComboBox()
        self.provider_select.addItems(["mock", "ollama", "local", "openai", "huggingface"])
        self.provider_select.currentTextChanged.connect(self._on_provider_changed)
        form.addRow("LLM provider:", self.provider_select)

        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("Model name (optional)")
        form.addRow("Model:", self.model_input)

        self.base_url_input = QLineEdit()
        self.base_url_input.setPlaceholderText("Only for Ollama")
        form.addRow("Base URL:", self.base_url_input)

        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setPlaceholderText("Required for OpenAI and Hugging Face")
        form.addRow("API key:", self.api_key_input)

        layout.addLayout(form)

        self.confirm_button = QPushButton("Start DREAM")
        self.confirm_button.clicked.connect(self._on_confirm)
        layout.addWidget(self.confirm_button, alignment=Qt.AlignRight)

        self.provider_select.setCurrentText("ollama")
        self._on_provider_changed(self.provider_select.currentText())

    def _on_confirm(self) -> None:
        name = self.name_input.text().strip()
        provider = self.provider_select.currentText()
        model = self.model_input.text().strip() or self._default_model(provider)
        api_key = self.api_key_input.text().strip()
        base_url = self.base_url_input.text().strip() or self._default_base_url(provider)

        if not name:
            QMessageBox.warning(self, "Missing name", "Please enter your name.")
            return

        if provider in {"openai", "huggingface"} and not api_key:
            QMessageBox.warning(self, "Missing API key", "Please enter your API key.")
            return

        try:
            self.state.initialize_llm(
                user_name=name,
                provider_name=provider,
                api_key=api_key,
                model=model,
                base_url=base_url,
            )
        except Exception as e:
            QMessageBox.critical(self, "Initialization failed", str(e))
            return

        self.accept()

    def _on_provider_changed(self, provider: str) -> None:
        self.model_input.setPlaceholderText(
            f"Model name (default: {self._default_model(provider)})"
        )

        uses_base_url = provider == "ollama"
        self.base_url_input.setEnabled(uses_base_url)
        self.base_url_input.setPlaceholderText(
            "Ollama server URL" if uses_base_url else "Not used for this provider"
        )
        if uses_base_url and not self.base_url_input.text().strip():
            self.base_url_input.setText(self._default_base_url(provider))

        uses_api_key = provider in {"openai", "huggingface"}
        self.api_key_input.setEnabled(uses_api_key)
        self.api_key_input.setPlaceholderText(
            "Required for this provider" if uses_api_key else "Not required for this provider"
        )

    def _default_model(self, provider: str) -> str:
        defaults = {
            "mock": "mock",
            "ollama": "qwen2.5:1.5b",
            "local": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
            "openai": "gpt-4o-mini",
            "huggingface": "meta-llama/Llama-3-8B-Instruct",
        }
        return defaults.get(provider, "")

    def _default_base_url(self, provider: str) -> str:
        defaults = {
            "ollama": "http://127.0.0.1:11434",
        }
        return defaults.get(provider, "")
