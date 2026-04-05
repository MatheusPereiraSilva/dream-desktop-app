# config/user_config.py

import json
from pathlib import Path
from typing import Dict, Any


def _ensure_directories(paths: Dict[str, Path]) -> None:
    """Create required directories if they don't exist."""
    for name, path in paths.items():
        if not isinstance(path, Path):
            continue

        if name == "config_file":
            path.parent.mkdir(parents=True, exist_ok=True)
        else:
            path.mkdir(parents=True, exist_ok=True)


def _write_config_file(config_path: Path, data: Dict[str, Any]) -> None:
    """Write config data to disk."""
    with config_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _read_config_file(config_path: Path) -> Dict[str, Any]:
    """Read config data from disk."""
    with config_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _merge_defaults(defaults: Dict[str, Any], user_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge user config with defaults.
    User values override defaults.
    """
    merged = defaults.copy()

    for key, value in user_data.items():
        if isinstance(value, dict) and key in merged:
            merged[key] = {**merged[key], **value}
        else:
            merged[key] = value

    return merged


def load_user_config(defaults: Dict[str, Any]) -> Dict[str, Any]:
    """
    Load user configuration.
    On first run, create directories and config.json using defaults.
    """

    paths = defaults["paths"]
    config_file: Path = paths["config_file"]

    # 1. Ensure base directories exist
    _ensure_directories(paths)

    # 2. First run: create config.json
    if not config_file.exists():
        initial_config = {
            "user_name": "User",
            "api_key": "",
            "llm_provider": defaults["llm_provider"],
            "model": defaults["model"],
            "base_url": defaults.get("base_url", "http://127.0.0.1:11434"),
            "ttl_base_days": defaults["ttl_base_days"],
            "ttl_max_days": defaults["ttl_max_days"],
            "max_retrieved_memories": defaults["max_retrieved_memories"],
            "enable_metrics": defaults["enable_metrics"],
            "debug": defaults["debug"],
        }

        _write_config_file(config_file, initial_config)
        return _merge_defaults(defaults, initial_config)

    # 3. Load existing config
    user_data = _read_config_file(config_file)

    # 4. Merge with defaults (forward compatibility)
    return _merge_defaults(defaults, user_data)
