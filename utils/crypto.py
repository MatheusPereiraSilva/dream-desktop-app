import hashlib
import secrets
from typing import Optional

# =========================
# Hashing helpers
# =========================

def sha256(text: str) -> str:
    """
    Generate a SHA-256 hash from a string.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha1(text: str) -> str:
    """
    Generate a SHA-1 hash from a string.
    (Use only for non-security-critical identifiers.)
    """
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


# =========================
# Token / ID helpers
# =========================

def random_token(length: int = 32) -> str:
    """
    Generate a cryptographically secure random token.
    """
    return secrets.token_hex(length)


def short_id(length: int = 8) -> str:
    """
    Generate a short, URL-safe identifier.
    """
    return secrets.token_urlsafe(length)[:length]


# =========================
# Comparison helpers
# =========================

def constant_time_compare(a: str, b: str) -> bool:
    """
    Compare two strings in constant time to avoid timing attacks.
    """
    return secrets.compare_digest(a, b)
