from PySide6.QtWidgets import QCheckBox
from PySide6.QtCore import Qt, QSize

class ToggleSwitch(QCheckBox):
    """
    A modern toggle switch widget.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(QSize(42, 22))
        self.setTristate(False)

        self.setStyleSheet("""
            QCheckBox {
                background-color: #dadce0;
                border-radius: 11px;
            }

            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 10px;
                background-color: white;
                margin: 1px;
            }

            QCheckBox::indicator:checked {
                margin-left: 21px;
            }

            QCheckBox:checked {
                background-color: #1a73e8;
            }
        """)

    # =========================
    # Convenience API
    # =========================

    def is_on(self) -> bool:
        return self.isChecked()

    def set_on(self, value: bool) -> None:
        self.setChecked(value)
