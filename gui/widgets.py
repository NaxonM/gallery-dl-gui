"""Reusable Tkinter widget helpers for the gallery-dl GUI."""

from __future__ import annotations

from typing import TYPE_CHECKING

import tkinter as tk
from tkinter import ttk

# Protected members are intentional when wiring to the application internals.
# pylint: disable=protected-access,too-many-arguments,too-many-positional-arguments

if TYPE_CHECKING:
    from .app import GalleryDLApp


def create_button(
    app: "GalleryDLApp",
    parent: ttk.Frame,
    text: str,
    command,
    style: str,
    column: int,
    tooltip: str | None = None,
    padx: tuple[int, int] | None = None,
    sticky: str = "w",
) -> ttk.Button:
    """Create a styled ttk.Button and bind an optional tooltip."""

    button = ttk.Button(parent, text=text, command=command, style=style)
    button.grid(column=column, row=0, padx=padx or (0, 0), sticky=sticky)
    if tooltip:
        app._add_tooltip(button, tooltip)
    return button


def configure_text_widget(widget: tk.Text, app: "GalleryDLApp") -> None:
    """Apply consistent colors and padding to Tk text widgets."""

    widget.configure(
        wrap="word",
        font=("Segoe UI", 10),
        bg=app.colors["panel"],
        fg=app.colors["text"],
        insertbackground=app.colors["contrast"],
        relief="flat",
        borderwidth=1,
        highlightthickness=1,
        highlightbackground=app.colors["muted"],
        highlightcolor=app.colors["accent"],
        padx=8,
        pady=6,
    )
