from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QComboBox,
    QMessageBox,
)
from pathlib import Path
import json

class SettingsDialog(QDialog):
    """
    Dialog for editing user settings such as API key and LLM provider.
    """

    def __init__(self, config: dict, config_file: Path, parent=None):
        super().__init__(parent)

        self.config = config
        self.config_file = config_file

        self.setWindowTitle("Settings")
        self.setMinimumWidth(400)

        self._build_ui()

    # =========================
    # UI
    # =========================

    def _build_ui(self) -> None:
        layout = QVBoxLayout()

        # --- User name ---
        layout.addWidget(QLabel("User name"))
        self.user_name_input = QLineEdit(self.config.get("user_name", "User"))
        layout.addWidget(self.user_name_input)

        # --- LLM provider ---
        layout.addWidget(QLabel("LLM Provider"))
        self.provider_combo = QComboBox()
        self.provider_combo.addItems(["mock", "local", "huggingface", "openai"])
        self.provider_combo.setCurrentText(self.config.get("llm_provider", "mock"))
        layout.addWidget(self.provider_combo)

        # --- Model ---
        layout.addWidget(QLabel("Model"))
        self.model_input = QLineEdit(self.config.get("model", ""))
        layout.addWidget(self.model_input)

        # --- API Key ---
        layout.addWidget(QLabel("API Key"))
        self.api_key_input = QLineEdit(self.config.get("api_key", ""))
        self.api_key_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.api_key_input)

        # --- Buttons ---
        buttons = QHBoxLayout()

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self._save)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)

        buttons.addStretch()
        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)

        layout.addLayout(buttons)
        self.setLayout(layout)

    # =========================
    # Actions
    # =========================

    def _save(self) -> None:
        self.config["user_name"] = self.user_name_input.text().strip()
        self.config["llm_provider"] = self.provider_combo.currentText()
        self.config["model"] = self.model_input.text().strip()
        self.config["api_key"] = self.api_key_input.text().strip()

        config_to_save = {
            "user_name": self.config["user_name"],
            "llm_provider": self.config["llm_provider"],
            "model": self.config["model"],
            "api_key": self.config["api_key"],
        }

        try:
            with self.config_file.open("w", encoding="utf-8") as f:
                json.dump(config_to_save, f, indent=2)

            QMessageBox.information(
                self,
                "Settings saved",
                "Settings saved successfully.\nRestart the app to apply changes.",
            )
            self.accept()

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to save settings:\n{e}",
            )
