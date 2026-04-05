import logging
import sys
from PySide6.QtWidgets import QApplication
from config.defaults import DEFAULTS
from config.user_config import load_user_config
from core.bootstrap import create_app
from ui.main_window import MainWindow
from ui.setup_dialog import SetupDialog


def load_default_config() -> dict:
    """
    Load configuration merged with local user settings.
    """
    config = load_user_config(DEFAULTS)
    config["research_mode"] = True
    config["debug_mode"] = bool(config.get("debug", True))
    config["log_level"] = logging.DEBUG if config["debug_mode"] else logging.INFO
    config["log_file"] = None
    return config


def main() -> None:
    config = load_default_config()
    state = create_app(config)
    app = QApplication(sys.argv)
    app.aboutToQuit.connect(state.shutdown)

    try:
        state.initialize_llm(
            user_name=config.get("user_name", "User"),
            provider_name=config.get("llm_provider", "mock"),
            api_key=config.get("api_key"),
            model=config.get("model"),
            base_url=config.get("base_url"),
        )
    except Exception:
        setup = SetupDialog(state=state)
        if setup.exec() != setup.Accepted:
            return

    window = MainWindow(state=state)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
