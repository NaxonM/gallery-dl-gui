"""Helpers for applying status text styling."""

from __future__ import annotations

import tkinter as tk
from typing import TYPE_CHECKING, Dict

if TYPE_CHECKING:
    # Import only for type checking to avoid importing the full app module
    from gui.app import GalleryDLApp

def create_status_palette(colors: Dict[str, str]) -> Dict[str, str]:
    """Return the mapping of status keywords to display colors."""

    return {
        "ready": colors["accent_alt"],
        "queued": colors["accent_light"],
        "running": colors["accent"],
        "completed": colors["success"],
        "success": colors["success"],
        "failed": colors["danger"],
        "error": colors["danger"],
        "stop": colors["warning"],
        "cancel": colors["warning"],
    }


def apply_status_color(app: "GalleryDLApp", text: str) -> None:
    """Update the status label according to the status palette."""

    palette = app.status_palette
    colors = getattr(app, "colors", {})
    color = palette.get("ready", colors.get("text", "#FFFFFF"))
    lowered = text.lower()
    for key, value in palette.items():
        if key in lowered:
            color = value
            break
    if isinstance(app.status_label, tk.Label):
        app.status_label.configure(fg=color)
