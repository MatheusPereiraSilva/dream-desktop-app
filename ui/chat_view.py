from collections.abc import Callable
from PySide6.QtWidgets import (
    QDialog,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QMessageBox,
)
from PySide6.QtCore import Qt, QThread, Signal
from core.state import AppState
from metrics import MetricEvent, MetricEventType
from ui.widgets import MessageBubble, MemoryBadge, ToggleSwitch
from ui.memory_review_dialog import MemoryReviewDialog


class ChatWorker(QThread):
    succeeded = Signal(str, object)
    failed = Signal(str)

    def __init__(self, orchestrator, text: str) -> None:
        super().__init__()
        self.orchestrator = orchestrator
        self.text = text

    def run(self) -> None:
        try:
            response = self.orchestrator.handle_user_message(self.text)
            metadata = self.orchestrator.get_last_response_metadata()
        except Exception as exc:
            self.failed.emit(str(exc))
            return

        self.succeeded.emit(response, metadata)


class ChatView(QWidget):
    """
    Main chat interface.
    """

    def __init__(
        self,
        *,
        state: AppState,
        on_conversation_changed: Callable[[], None] | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.state = state
        self.on_conversation_changed = on_conversation_changed
        self._worker: ChatWorker | None = None

        self._build_ui()
        self.refresh_from_state()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        header_layout = QHBoxLayout()
        self.conversation_label = QLabel("No active conversation")
        self.conversation_label.setStyleSheet("font-weight: bold;")

        self.memory_label = QLabel("Save as memory")
        self.memory_toggle = ToggleSwitch()
        self.memory_toggle.toggled.connect(self._on_memory_toggled)

        header_layout.addWidget(self.conversation_label)
        header_layout.addStretch()
        header_layout.addWidget(self.memory_label)
        header_layout.addWidget(self.memory_toggle)
        layout.addLayout(header_layout)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.messages_container = QWidget()
        self.messages_layout = QVBoxLayout(self.messages_container)
        self.messages_layout.setAlignment(Qt.AlignTop)

        self.scroll_area.setWidget(self.messages_container)
        layout.addWidget(self.scroll_area)

        input_layout = QHBoxLayout()

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Type your message...")
        self.input_field.returnPressed.connect(self._on_send)

        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self._on_send)

        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.send_button)
        layout.addLayout(input_layout)

    def refresh_from_state(self, *, render_messages: bool = True) -> None:
        conversation = self.state.conversation_manager.get_active_conversation()
        self._set_memory_toggle_state(conversation.memory_opt_in if conversation else False)
        self.conversation_label.setText(
            self._conversation_title(conversation)
        )
        self._update_interaction_state(conversation)
        if render_messages:
            self._render_messages()

    def start_new_conversation(self) -> None:
        active = self.state.conversation_manager.get_active_conversation()
        if active:
            if active.is_closed:
                pass
            elif active.messages and self.state.orchestrator is not None:
                self._finalize_active_conversation(active.memory_opt_in)
            elif not active.messages:
                self.state.conversation_manager.delete_conversation(active.id)

        self.state.conversation_manager.start_new_conversation()
        self.refresh_from_state()
        self._notify_conversation_changed()

    def _finalize_active_conversation(self, save_memory: bool) -> None:
        conversation = self.state.conversation_manager.close_active_conversation()
        if conversation is None:
            return

        self.state.metrics.handle_event(
            MetricEvent(MetricEventType.CONVERSATION_CLOSED)
        )

        if (
            not save_memory
            or not conversation.messages
            or self.state.orchestrator is None
        ):
            return

        episodic_unit = self.state.orchestrator.build_memory_candidate(conversation)
        if episodic_unit is None:
            QMessageBox.information(
                self,
                "Memory skipped",
                "This conversation did not produce a valid memory candidate.",
            )
            return

        dialog = MemoryReviewDialog(episodic_unit, self)
        if dialog.exec() == QDialog.Accepted:
            self.state.orchestrator.persist_memory(dialog.episodic_unit)
            conversation.linked_memory_id = dialog.episodic_unit.id
            if dialog.episodic_unit.topic:
                conversation.title = dialog.episodic_unit.topic
            self.state.conversation_manager.store.save_conversation(conversation)
            QMessageBox.information(
                self,
                "Memory saved",
                f"Memory saved for topic: {dialog.episodic_unit.topic or 'untitled topic'}",
            )

    def _on_send(self) -> None:
        text = self.input_field.text().strip()
        if (
            not text
            or self.state.orchestrator is None
            or self._worker is not None
        ):
            return

        current = self.state.conversation_manager.get_active_conversation()
        if current is None:
            self.state.conversation_manager.start_new_conversation()

        self.input_field.clear()
        self._set_busy(True)
        self.refresh_from_state()
        self._add_message(MessageBubble(role="user", content=text))

        self._worker = ChatWorker(self.state.orchestrator, text)
        self._worker.succeeded.connect(self._on_response_ready)
        self._worker.failed.connect(self._on_response_failed)
        self._worker.finished.connect(self._on_worker_finished)
        self._worker.start()

    def _render_messages(self) -> None:
        while self.messages_layout.count():
            item = self.messages_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        conversation = self.state.conversation_manager.get_active_conversation()
        if not conversation:
            return

        for message in conversation.messages:
            self._add_message(
                MessageBubble(role=message.role, content=message.content)
            )

    def _add_message(self, bubble: MessageBubble) -> None:
        self.messages_layout.addWidget(bubble)
        self._scroll_to_bottom()

    def _scroll_to_bottom(self) -> None:
        scrollbar = self.scroll_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _on_response_ready(self, response: str, metadata: object) -> None:
        bubble = MessageBubble(role="assistant", content=response)
        if isinstance(metadata, dict) and metadata.get("used_memory"):
            badge = MemoryBadge()
            if metadata.get("memory_only"):
                badge.show_memory_only()
            else:
                badge.show_used()
            bubble.add_widget(badge)

        self._add_message(bubble)

    def _on_response_failed(self, error: str) -> None:
        self._add_message(
            MessageBubble(role="system", content=f"Request failed: {error}")
        )

    def _on_worker_finished(self) -> None:
        if self._worker is not None:
            self._worker.deleteLater()
            self._worker = None

        self.refresh_from_state(render_messages=False)
        self._set_busy(False)
        self._notify_conversation_changed()

    def _on_memory_toggled(self, checked: bool) -> None:
        conversation = self.state.conversation_manager.get_active_conversation()
        if conversation is None:
            conversation = self.state.conversation_manager.start_new_conversation()
            self.conversation_label.setText(conversation.title)

        self.state.conversation_manager.set_memory_opt_in(checked)
        self._notify_conversation_changed()

    def _set_busy(self, busy: bool) -> None:
        conversation = self.state.conversation_manager.get_active_conversation()
        is_closed = conversation.is_closed if conversation else False
        self.input_field.setEnabled((not busy) and (not is_closed))
        self.send_button.setEnabled((not busy) and (not is_closed))
        self.memory_toggle.setEnabled((not busy) and (not is_closed))

    def _set_memory_toggle_state(self, enabled: bool) -> None:
        blocked = self.memory_toggle.blockSignals(True)
        self.memory_toggle.set_on(enabled)
        self.memory_toggle.blockSignals(blocked)

    def _notify_conversation_changed(self) -> None:
        if self.on_conversation_changed is not None:
            self.on_conversation_changed()

    def _conversation_title(self, conversation) -> str:
        if conversation is None:
            return "No active conversation"
        suffix = ""
        return f"{conversation.title}{suffix}"

    def _update_interaction_state(self, conversation) -> None:
        self.input_field.setPlaceholderText(
            "Type your message..."
        )
        self.input_field.setEnabled(self._worker is None)
        self.send_button.setEnabled(self._worker is None)
        self.memory_toggle.setEnabled(self._worker is None)
