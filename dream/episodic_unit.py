from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
import uuid

@dataclass
class EpisodicUnit:
    """
    Atomic unit of episodic memory in the DREAM architecture.
    """

    # =========================
    # Identity
    # =========================

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    user_id: Optional[str] = None

    # =========================
    # Core memory content
    # =========================

    summary: str = ""
    embedding: Optional[List[float]] = None
    topic: Optional[str] = None

    # =========================
    # Lifecycle
    # =========================

    created_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    visits: int = 0

    # =========================
    # Optional signals
    # =========================

    importance_score: Optional[float] = None

    # =========================
    # Helpers
    # =========================

    def is_expired(self, now: Optional[datetime] = None) -> bool:
        """
        Check whether this episodic unit is expired.
        """
        if not self.expires_at:
            return False

        now = now or datetime.utcnow()
        return now >= self.expires_at

    def register_visit(self) -> None:
        """
        Register a reuse of this memory.
        """
        self.visits += 1
