from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import QTimer

from core.state import AppState


class MetricsPanel(QWidget):
    def __init__(self, *, state: AppState, parent=None) -> None:
        super().__init__(parent)
        self.state = state

        self.layout = QVBoxLayout(self)
        self.labels: dict[str, QLabel] = {}

        self._build_ui()

        # Atualiza a cada 1s
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(1000)

    def _build_ui(self) -> None:
        title = QLabel("Metrics (runtime)")
        title.setStyleSheet("font-weight: bold;")
        self.layout.addWidget(title)

        for key in [
            "uptime_seconds",
            "llm_calls",
            "avg_llm_latency",
            "memory_reads",
            "memory_only_responses",
            "episodic_units_created",
            "episodic_units_reused",
            "conversations_started",
            "conversations_closed",
        ]:
            label = QLabel()
            self.labels[key] = label
            self.layout.addWidget(label)

        self.refresh()

    def refresh(self) -> None:
        metrics = self.state.metrics.snapshot()

        self.labels["uptime_seconds"].setText(
            f"Uptime: {int(metrics['uptime_seconds'])}s"
        )
        self.labels["llm_calls"].setText(
            f"LLM calls: {metrics['llm_calls']}"
        )
        self.labels["avg_llm_latency"].setText(
            f"Avg LLM latency: {metrics['avg_llm_latency']}s"
        )
        self.labels["memory_reads"].setText(
            f"Memory reads: {metrics['memory_reads']}"
        )
        self.labels["memory_only_responses"].setText(
            f"Memory-only responses: {metrics['memory_only_responses']}"
        )
        self.labels["episodic_units_created"].setText(
            f"Episodic units created: {metrics['episodic_units_created']}"
        )
        self.labels["episodic_units_reused"].setText(
            f"Episodic units reused: {metrics['episodic_units_reused']}"
        )
        self.labels["conversations_started"].setText(
            f"Conversations started: {metrics['conversations_started']}"
        )
        self.labels["conversations_closed"].setText(
            f"Conversations closed: {metrics['conversations_closed']}"
        )
