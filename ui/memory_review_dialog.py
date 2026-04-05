from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QDialogButtonBox,
)
from dream.episodic_unit import EpisodicUnit


class MemoryReviewDialog(QDialog):
    """
    Review and optionally edit the memory candidate before persisting it.
    """

    def __init__(self, episodic_unit: EpisodicUnit, parent=None) -> None:
        super().__init__(parent)
        self.episodic_unit = episodic_unit

        self.setWindowTitle("Review memory")
        self.resize(560, 360)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.topic_input = QLineEdit(self.episodic_unit.topic or "")
        self.summary_input = QTextEdit(self.episodic_unit.summary)

        form.addRow("Topic", self.topic_input)
        form.addRow("Summary", self.summary_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel,
            parent=self,
        )
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _accept(self) -> None:
        self.episodic_unit.topic = self.topic_input.text().strip() or None
        self.episodic_unit.summary = self.summary_input.toPlainText().strip()
        if not self.episodic_unit.summary:
            return
        self.accept()
