# config/defaults.py

from pathlib import Path

# =========================
# Application
# =========================

APP_NAME = "DREAM Desktop"
APP_VERSION = "0.1.0"

# =========================
# Paths (local-first)
# =========================

BASE_DIR = Path(__file__).resolve().parent.parent / "runtime_data"

DATA_DIR = BASE_DIR / "data"
CONVERSATIONS_DIR = DATA_DIR / "conversations"
MEMORY_DIR = DATA_DIR / "memory"
VECTORS_DIR = DATA_DIR / "vectors"

CONFIG_FILE = BASE_DIR / "config.json"

# =========================
# LLM defaults
# =========================

DEFAULT_LLM_PROVIDER = "ollama"   # mock | local | ollama | openai | huggingface

DEFAULT_MODEL = "qwen2.5:1.5b"
DEFAULT_BASE_URL = "http://127.0.0.1:11434"

# =========================
# DREAM (memory)
# =========================

TTL_BASE_DAYS = 7
TTL_MAX_DAYS = 365

MAX_RETRIEVED_MEMORIES = 5

# =========================
# Metrics & Debug
# =========================

ENABLE_METRICS = True
ENABLE_DEBUG_MODE = True

# =========================
# Aggregated defaults
# =========================

DEFAULTS = {
    "app_name": APP_NAME,
    "app_version": APP_VERSION,

    "paths": {
        "base": BASE_DIR,
        "data": DATA_DIR,
        "conversations": CONVERSATIONS_DIR,
        "memory": MEMORY_DIR,
        "vectors": VECTORS_DIR,
        "config_file": CONFIG_FILE,
    },

    "llm_provider": DEFAULT_LLM_PROVIDER,
    "model": DEFAULT_MODEL,
    "base_url": DEFAULT_BASE_URL,

    "ttl_base_days": TTL_BASE_DAYS,
    "ttl_max_days": TTL_MAX_DAYS,

    "max_retrieved_memories": MAX_RETRIEVED_MEMORIES,

    "enable_metrics": ENABLE_METRICS,
    "debug": ENABLE_DEBUG_MODE,
}
