from datetime import datetime, timedelta
from time import time
from typing import Optional

# =========================
# Time sources
# =========================

def now_utc() -> datetime:
    """
    Current UTC datetime.
    """
    return datetime.utcnow()


def now_ts() -> float:
    """
    Current UNIX timestamp (seconds).
    """
    return time()


# =========================
# Duration helpers
# =========================

def elapsed_seconds(start_ts: float, end_ts: Optional[float] = None) -> float:
    """
    Elapsed time in seconds since start_ts.
    """
    end_ts = end_ts or time()
    return end_ts - start_ts


def elapsed_since(start_dt: datetime, end_dt: Optional[datetime] = None) -> timedelta:
    """
    Elapsed timedelta since start_dt.
    """
    end_dt = end_dt or datetime.utcnow()
    return end_dt - start_dt


# =========================
# Formatting helpers
# =========================

def format_duration(seconds: float) -> str:
    """
    Format duration in seconds into a human-readable string.
    """
    seconds = int(seconds)

    if seconds < 60:
        return f"{seconds}s"

    minutes, sec = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes}m {sec}s"

    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours}h {minutes}m"

    days, hours = divmod(hours, 24)
    return f"{days}d {hours}h"
