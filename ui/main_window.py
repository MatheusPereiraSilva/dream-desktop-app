from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QSplitter,
)
from PySide6.QtCore import Qt

from core.state import AppState
from ui.chat_view import ChatView
from ui.conversation_list import ConversationList
from ui.metrics_panel import MetricsPanel


class MainWindow(QMainWindow):
    """
    Main application window for DREAM.
    Hosts conversations, chat, and the metrics panel.
    """

    def __init__(
        self,
        *,
        state: AppState,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.state = state

        self.setWindowTitle("DREAM")
        self.resize(1280, 760)

        self._build_ui()

    def _build_ui(self) -> None:
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Horizontal)

        self.conversation_list = ConversationList(
            self.state.conversation_manager,
            self._on_conversation_selected,
            self._on_new_conversation,
        )
        self.conversation_list.setMinimumWidth(260)
        splitter.addWidget(self.conversation_list)

        self.chat_view = ChatView(
            state=self.state,
            on_conversation_changed=self._sync_views,
        )
        splitter.addWidget(self.chat_view)

        self.metrics_panel = MetricsPanel(
            state=self.state,
        )
        self.metrics_panel.setMinimumWidth(260)
        splitter.addWidget(self.metrics_panel)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 4)
        splitter.setStretchFactor(2, 1)

        layout.addWidget(splitter)
        self._sync_views()

    def _sync_views(self) -> None:
        self.chat_view.refresh_from_state()
        self.conversation_list.refresh()

    def _on_new_conversation(self) -> None:
        self.chat_view.start_new_conversation()

    def _on_conversation_selected(self, conversation_id: str) -> None:
        self.chat_view.refresh_from_state()
