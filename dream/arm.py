from datetime import datetime, timedelta
from typing import Optional
from dream.episodic_unit import EpisodicUnit

class AdaptiveRetentionMechanism:
    """
    Adaptive Retention Mechanism (ARM).

    Controls the lifecycle of episodic memories by dynamically
    adjusting their expiration time based on usage.
    """

    def __init__(
        self,
        ttl_base_days: int = 7,
        ttl_max_days: int = 365,
    ) -> None:
        self.ttl_base_days = ttl_base_days
        self.ttl_max_days = ttl_max_days

    # =========================
    # Public API
    # =========================

    def initialize(self, episodic_unit: EpisodicUnit) -> None:
        """
        Initialize TTL for a newly created episodic unit.
        """
        episodic_unit.visits = 0
        episodic_unit.expires_at = self._compute_expiration(
            visits=episodic_unit.visits
        )

    def register_visit(self, episodic_unit: EpisodicUnit) -> None:
        """
        Register a reuse of a memory and extend its TTL.
        """
        episodic_unit.register_visit()
        episodic_unit.expires_at = self._compute_expiration(
            visits=episodic_unit.visits
        )

    def is_valid(
        self,
        episodic_unit: EpisodicUnit,
        now: Optional[datetime] = None
    ) -> bool:
        """
        Check if an episodic unit is still valid (not expired).
        """
        return not episodic_unit.is_expired(now)

    # =========================
    # Internal helpers
    # =========================

    def _compute_expiration(self, visits: int) -> datetime:
        """
        Compute expiration datetime based on number of visits.
        """
        ttl_days = self.ttl_base_days * (2 ** visits)
        ttl_days = min(ttl_days, self.ttl_max_days)

        return datetime.utcnow() + timedelta(days=ttl_days)
