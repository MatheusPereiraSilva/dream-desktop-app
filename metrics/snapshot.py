from dataclasses import dataclass
from typing import Optional
from metrics.counters import Metrics

@dataclass(frozen=True)
class MetricsSnapshot:
    """
    Immutable snapshot of metrics at a given moment.
    """

    # =========================
    # LLM
    # =========================
    llm_calls: int
    llm_failures: int
    avg_llm_latency: float

    # =========================
    # Memory (DREAM)
    # =========================
    memory_reads: int
    memory_only_responses: int
    episodic_units_created: int
    episodic_units_reused: int
    episodic_units_expired: int

    # =========================
    # Conversations
    # =========================
    conversations_started: int
    conversations_closed: int

    # =========================
    # Runtime
    # =========================
    uptime_seconds: float


def snapshot(metrics: Metrics) -> MetricsSnapshot:
    """
    Create an immutable snapshot of the current metrics state.
    """
    return MetricsSnapshot(
        # LLM
        llm_calls=metrics.llm_calls,
        llm_failures=metrics.llm_failures,
        avg_llm_latency=metrics.avg_llm_latency,

        # Memory
        memory_reads=metrics.memory_reads,
        memory_only_responses=metrics.memory_only_responses,
        episodic_units_created=metrics.episodic_units_created,
        episodic_units_reused=metrics.episodic_units_reused,
        episodic_units_expired=metrics.episodic_units_expired,

        # Conversations
        conversations_started=metrics.conversations_started,
        conversations_closed=metrics.conversations_closed,

        # Runtime
        uptime_seconds=metrics.uptime_seconds,
    )
