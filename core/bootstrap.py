import logging
from utils import configure_logging, get_logger
from core.state import AppState, AppFlags
from core.conversation_manager import ConversationManager
from metrics import Metrics
from storage.conversations import ConversationStore

logger = get_logger(__name__)


def create_app(config: dict) -> AppState:
    configure_logging(
        level=config.get("log_level", logging.INFO),
        log_file=config.get("log_file"),
    )

    logger.info("Bootstrapping DREAM application")

    metrics = Metrics()
    conversation_store = ConversationStore(session_only=True)
    conversation_manager = ConversationManager(store=conversation_store)
    flags = AppFlags(
        research_mode=config.get("research_mode", True),
        debug_mode=config.get("debug_mode", False),
    )

    state = AppState(
        metrics=metrics,
        conversation_manager=conversation_manager,
        conversation_store=conversation_store,
        flags=flags,
    )

    logger.info("DREAM application ready")
    return state
