from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
)
from PySide6.QtCore import Qt

class MessageBubble(QWidget):
    """
    Visual representation of a single chat message.
    """

    ROLE_STYLES = {
        "user": {
            "bg": "#e8f0fe",
            "border": "#c6dafc",
            "text": "#1a73e8",
            "align": Qt.AlignRight,
            "label": "User",
        },
        "assistant": {
            "bg": "#e6f4ea",
            "border": "#c4e7d4",
            "text": "#137333",
            "align": Qt.AlignLeft,
            "label": "Assistant",
        },
        "system": {
            "bg": "#f1f3f4",
            "border": "#dadce0",
            "text": "#5f6368",
            "align": Qt.AlignCenter,
            "label": "System",
        },
    }

    def __init__(self, role: str, content: str, parent=None):
        super().__init__(parent)

        self.role = role if role in self.ROLE_STYLES else "system"
        self.content = content

        self._build_ui()

    # =========================
    # UI
    # =========================

    def _build_ui(self) -> None:
        style = self.ROLE_STYLES[self.role]

        outer_layout = QHBoxLayout(self)
        outer_layout.setContentsMargins(0, 2, 0, 2)

        if style["align"] == Qt.AlignRight:
            outer_layout.addStretch()

        bubble = QWidget()
        bubble_layout = QVBoxLayout(bubble)
        bubble_layout.setContentsMargins(8, 6, 8, 6)
        bubble_layout.setSpacing(4)

        # Sender label
        sender_label = QLabel(style["label"])
        sender_label.setStyleSheet(f"""
            QLabel {{
                color: {style["text"]};
                font-size: 9px;
                font-weight: bold;
            }}
        """)

        # Content
        content_label = QLabel(self.content)
        content_label.setWordWrap(True)
        content_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        content_label.setStyleSheet(f"""
            QLabel {{
                color: {style["text"]};
                font-size: 12px;
            }}
        """)

        bubble_layout.addWidget(sender_label)
        bubble_layout.addWidget(content_label)

        bubble.setStyleSheet(f"""
            QWidget {{
                background-color: {style["bg"]};
                border: 1px solid {style["border"]};
                border-radius: 10px;
            }}
        """)

        outer_layout.addWidget(bubble)

        if style["align"] == Qt.AlignLeft:
            outer_layout.addStretch()

    # =========================
    # Extension points
    # =========================

    def add_widget(self, widget: QWidget) -> None:
        """
        Add an auxiliary widget (e.g., MemoryBadge) below the message.
        """
        self.layout().itemAt(0).widget().layout().addWidget(widget)
