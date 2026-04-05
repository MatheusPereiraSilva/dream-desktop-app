from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QMessageBox,
)
from PySide6.QtCore import Qt
from core.models import Conversation


class ConversationList(QWidget):
    """
    Sidebar widget that displays and manages the list of conversations.
    """

    def __init__(
        self,
        conversation_manager,
        on_select_callback,
        on_new_callback,
        parent=None,
    ):
        super().__init__(parent)

        self.conversation_manager = conversation_manager
        self.on_select_callback = on_select_callback
        self.on_new_callback = on_new_callback

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        title = QLabel("Conversations")
        title.setStyleSheet("font-weight: bold;")
        layout.addWidget(title)

        self.new_btn = QPushButton("New conversation")
        self.new_btn.clicked.connect(self.on_new_callback)
        layout.addWidget(self.new_btn)

        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self._on_item_clicked)

        self.delete_btn = QPushButton("Delete conversation")
        self.delete_btn.clicked.connect(self._delete_selected)

        layout.addWidget(self.list_widget)
        layout.addWidget(self.delete_btn)

    def refresh(self) -> None:
        """
        Reload the conversation list from the ConversationManager.
        """
        active = self.conversation_manager.get_active_conversation()
        active_id = active.id if active else None

        self.list_widget.clear()
        conversations = self.conversation_manager.list_conversations()

        for conv in conversations:
            item = QListWidgetItem(self._format_title(conv))
            item.setData(Qt.UserRole, conv.id)

            if conv.memory_opt_in:
                item.setForeground(Qt.darkGreen)

            if not conv.is_closed:
                item.setFont(self._bold_font(item.font()))
            else:
                item.setForeground(Qt.gray)

            self.list_widget.addItem(item)

            if conv.id == active_id:
                self.list_widget.setCurrentItem(item)

    def _format_title(self, conv: Conversation) -> str:
        status = "[closed]" if conv.is_closed else "[open]"
        memory = "[memory]" if conv.memory_opt_in else ""
        return f"{status} {memory} {conv.title}".strip()

    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        conv_id = item.data(Qt.UserRole)

        conversation = self.conversation_manager.set_active_conversation(conv_id)
        if conversation:
            self.on_select_callback(conv_id)

    def _delete_selected(self) -> None:
        item = self.list_widget.currentItem()
        if not item:
            return

        conv_id = item.data(Qt.UserRole)

        confirm = QMessageBox.question(
            self,
            "Delete conversation",
            "Are you sure you want to permanently delete this conversation?",
            QMessageBox.Yes | QMessageBox.No,
        )

        if confirm != QMessageBox.Yes:
            return

        self.conversation_manager.delete_conversation(conv_id)
        self.refresh()

    def _bold_font(self, font):
        font.setBold(True)
        return font
