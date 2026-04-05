from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any

class MetricEventType(Enum):
    """
    Semantic events emitted by the system.
    """

    # LLM
    LLM_CALL = "llm_call"
    LLM_FAILURE = "llm_failure"

    # Memory (DREAM)
    MEMORY_READ = "memory_read"
    MEMORY_ONLY_RESPONSE = "memory_only_response"
    EPISODIC_UNIT_CREATED = "episodic_unit_created"
    EPISODIC_UNIT_REUSED = "episodic_unit_reused"
    EPISODIC_UNIT_EXPIRED = "episodic_unit_expired"

    # Conversation
    CONVERSATION_STARTED = "conversation_started"
    CONVERSATION_CLOSED = "conversation_closed"


@dataclass
class MetricEvent:
    """
    Represents a single metric event occurrence.
    """

    event_type: MetricEventType
    timestamp: datetime = field(default_factory=datetime.utcnow)

    # Optional contextual data
    data: Optional[Dict[str, Any]] = None
