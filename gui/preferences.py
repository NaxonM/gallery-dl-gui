"""Lightweight persistence helpers for the gallery-dl GUI."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict

_CONFIG_DIR_NAME = "gallery-dl"
_CONFIG_FILE_NAME = "gui-settings.json"


def _config_directory() -> Path:
    base = os.environ.get("APPDATA")
    if base:
        return Path(base) / _CONFIG_DIR_NAME
    return Path.home() / ".config" / _CONFIG_DIR_NAME


def _config_path() -> Path:
    return _config_directory() / _CONFIG_FILE_NAME


def load_preferences() -> Dict[str, Any]:
    """Load persisted GUI preferences if available."""

    path = _config_path()
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        return {}
    except OSError:
        return {}
    if isinstance(data, dict):
        return data
    return {}


def save_preferences(data: Dict[str, Any]) -> None:
    """Persist GUI preferences to disk."""

    path = _config_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, sort_keys=True)
    except OSError:
        # Silently ignore persistence errors so the GUI can exit normally.
        return
