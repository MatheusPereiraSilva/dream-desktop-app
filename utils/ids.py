import uuid
import hashlib
from typing import Optional

# =========================
# UUID helpers
# =========================

def uuid4() -> str:
    """
    Generate a random UUID4 string.
    """
    return str(uuid.uuid4())


def uuid_from_text(text: str, namespace: Optional[uuid.UUID] = None) -> str:
    """
    Generate a deterministic UUID from text.
    Useful for reproducible identifiers.
    """
    namespace = namespace or uuid.NAMESPACE_DNS
    return str(uuid.uuid5(namespace, text))


# =========================
# Short IDs
# =========================

def short_id(length: int = 8) -> str:
    """
    Generate a short deterministic-looking ID based on UUID4.
    """
    return uuid.uuid4().hex[:length]


# =========================
# Hash-based IDs
# =========================

def hash_id(text: str, length: int = 12) -> str:
    """
    Generate a short hash-based identifier from text.
    """
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return digest[:length]
