from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt

class MemoryBadge(QLabel):
    """
    Small visual badge indicating that memory was used
    in generating the assistant response.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setText("🧠 Memory")
        self.setAlignment(Qt.AlignCenter)

        self.setStyleSheet("""
            QLabel {
                background-color: #e6f4ea;
                color: #137333;
                border: 1px solid #c4e7d4;
                border-radius: 8px;
                padding: 2px 6px;
                font-size: 10px;
            }
        """)

        self.hide()

    # =========================
    # Public API
    # =========================

    def show_used(self) -> None:
        """
        Show badge indicating memory was used.
        """
        self.setText("🧠 Memory")
        self.show()

    def show_memory_only(self) -> None:
        """
        Show badge indicating a memory-only response.
        """
        self.setText("🧠 Memory-only")
        self.show()

    def clear(self) -> None:
        """
        Hide the badge.
        """
        self.hide()
