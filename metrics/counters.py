from dataclasses import dataclass, field
from typing import List, Dict
from time import time
from metrics.events import MetricEvent, MetricEventType

@dataclass
class Metrics:
    """
    Aggregated metrics collected during application runtime.
    """

    # =========================
    # LLM
    # =========================
    llm_calls: int = 0
    llm_failures: int = 0
    llm_latencies: List[float] = field(default_factory=list)

    # =========================
    # Memory (DREAM)
    # =========================
    memory_reads: int = 0
    memory_only_responses: int = 0
    episodic_units_created: int = 0
    episodic_units_reused: int = 0
    episodic_units_expired: int = 0

    # =========================
    # Conversations
    # =========================
    conversations_started: int = 0
    conversations_closed: int = 0

    # =========================
    # Runtime
    # =========================
    started_at: float = field(default_factory=time)

    # =========================
    # Event handling
    # =========================

    def handle_event(self, event: MetricEvent) -> None:
        """
        Handle a metric event and update counters accordingly.
        """
        et = event.event_type

        # --- LLM ---
        if et == MetricEventType.LLM_CALL:
            self.llm_calls += 1
            if event.data and "latency" in event.data:
                self.llm_latencies.append(event.data["latency"])

        elif et == MetricEventType.LLM_FAILURE:
            self.llm_failures += 1

        # --- Memory ---
        elif et == MetricEventType.MEMORY_READ:
            self.memory_reads += 1

        elif et == MetricEventType.MEMORY_ONLY_RESPONSE:
            self.memory_only_responses += 1

        elif et == MetricEventType.EPISODIC_UNIT_CREATED:
            self.episodic_units_created += 1

        elif et == MetricEventType.EPISODIC_UNIT_REUSED:
            self.episodic_units_reused += 1

        elif et == MetricEventType.EPISODIC_UNIT_EXPIRED:
            self.episodic_units_expired += 1

        # --- Conversations ---
        elif et == MetricEventType.CONVERSATION_STARTED:
            self.conversations_started += 1

        elif et == MetricEventType.CONVERSATION_CLOSED:
            self.conversations_closed += 1

    # =========================
    # Derived metrics
    # =========================

    @property
    def avg_llm_latency(self) -> float:
        if not self.llm_latencies:
            return 0.0
        return sum(self.llm_latencies) / len(self.llm_latencies)

    @property
    def uptime_seconds(self) -> float:
        return time() - self.started_at

    # =========================
    # Public read-only API
    # =========================

    def snapshot(self) -> Dict[str, float | int]:
        """
        Return an immutable snapshot of current metrics
        for UI consumption.
        """
        return {
            # LLM
            "llm_calls": self.llm_calls,
            "llm_failures": self.llm_failures,
            "avg_llm_latency": round(self.avg_llm_latency, 3),

            # Memory
            "memory_reads": self.memory_reads,
            "memory_only_responses": self.memory_only_responses,
            "episodic_units_created": self.episodic_units_created,
            "episodic_units_reused": self.episodic_units_reused,
            "episodic_units_expired": self.episodic_units_expired,

            # Conversations
            "conversations_started": self.conversations_started,
            "conversations_closed": self.conversations_closed,

            # Runtime
            "uptime_seconds": round(self.uptime_seconds, 1),
        }
