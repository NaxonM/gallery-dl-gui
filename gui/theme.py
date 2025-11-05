from __future__ import annotations

from typing import Dict

import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk


def get_nord_colors() -> Dict[str, str]:
    """Return a copy of the GUI color palette."""
    return {
        "bg": "#2E3440",  # nord0
        "surface": "#3B4252",  # nord1
        "panel": "#434C5E",  # nord2
        "muted": "#4C566A",  # nord3
        "text": "#D8DEE9",  # nord4
        "text_alt": "#E5E9F0",  # nord5
        "contrast": "#ECEFF4",  # nord6
        "accent": "#5E81AC",  # nord10
        "accent_light": "#88C0D0",  # nord8
        "accent_alt": "#81A1C1",  # nord9
        "success": "#A3BE8C",  # nord14
        "warning": "#EBCB8B",  # nord13
        "danger": "#BF616A",  # nord11
        "pause": "#B48EAD",  # nord15
    }


def configure_theme(style: ttk.Style, colors: Dict[str, str]) -> None:
    """Apply fonts and ttk styling for the application."""
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    default_font = tkfont.nametofont("TkDefaultFont")
    default_font.configure(family="Segoe UI", size=10)
    heading_font = tkfont.nametofont("TkHeadingFont")
    heading_font.configure(family="Segoe UI", size=10, weight="bold")
    menu_font = tkfont.nametofont("TkMenuFont")
    menu_font.configure(family="Segoe UI", size=10)

    style.configure("TFrame", background=colors["surface"], padding=6)
    style.configure("Main.TFrame", background=colors["surface"], padding=16)
    style.configure("Surface.TFrame", background=colors["surface"], padding=6)
    style.configure("Status.TFrame", background=colors["surface"], padding=6)

    style.configure("TLabel", background=colors["surface"], foreground=colors["text"])
    style.configure("TCheckbutton", background=colors["surface"], foreground=colors["text"])
    style.map("TCheckbutton", background=[("active", colors["panel"])])
    style.configure(
        "Badge.TLabel",
        background=colors["panel"],
        foreground=colors["text"],
        padding=(8, 2),
        borderwidth=0,
        relief="flat",
    )
    style.configure(
        "BadgeActive.TLabel",
        background=colors["accent"],
        foreground=colors["contrast"],
        padding=(8, 2),
        borderwidth=0,
        relief="flat",
    )

    style.configure(
        "Card.TLabelframe",
        background=colors["panel"],
        foreground=colors["text"],
        borderwidth=1,
        relief="solid",
        bordercolor=colors["muted"],
    )
    style.configure(
        "Card.TLabelframe.Label",
        background=colors["panel"],
        foreground=colors["text"],
        font=("Segoe UI", 10, "bold"),
    )

    style.configure(
        "TButton",
        padding=(10, 6),
        background=colors["muted"],
        foreground=colors["text"],
        relief="flat",
    )
    style.map(
        "TButton",
        background=[
            ("active", colors["accent_light"]),
            ("pressed", colors["accent"]),
            ("disabled", colors["muted"]),
        ],
        foreground=[("disabled", colors["muted"])],
    )
    style.configure(
        "Accent.TButton",
        padding=(10, 6),
        background=colors["accent"],
        foreground=colors["contrast"],
        borderwidth=0,
        relief="flat",
    )
    style.map(
        "Accent.TButton",
        background=[
            ("active", colors["accent_light"]),
            ("pressed", colors["accent_alt"]),
            ("disabled", colors["muted"]),
        ],
        foreground=[("disabled", colors["muted"])],
    )
    style.configure(
        "Danger.TButton",
        padding=(10, 6),
        background=colors["danger"],
        foreground=colors["contrast"],
        borderwidth=0,
        relief="flat",
    )
    style.map(
        "Danger.TButton",
        background=[
            ("active", "#d46d79"),
            ("pressed", "#a94e58"),
            ("disabled", colors["muted"]),
        ],
        foreground=[("disabled", colors["muted"])],
    )
    style.configure(
        "Secondary.TButton",
        padding=(10, 6),
        background=colors["muted"],
        foreground=colors["text"],
        borderwidth=0,
        relief="flat",
    )
    style.map(
        "Secondary.TButton",
        background=[
            ("active", colors["panel"]),
            ("pressed", colors["muted"]),
            ("disabled", colors["muted"]),
        ],
        foreground=[("disabled", colors["muted"])],
    )

    style.configure(
        "TEntry",
        padding=4,
        fieldbackground=colors["panel"],
        foreground=colors["text"],
    )
    style.configure(
        "Input.TEntry",
        padding=4,
        fieldbackground=colors["panel"],
        foreground=colors["text"],
    )
    style.map(
        "Input.TEntry",
        fieldbackground=[("focus", colors["muted"])],
    )
    style.configure(
        "Command.TEntry",
        padding=4,
        fieldbackground=colors["muted"],
        foreground=colors["contrast"],
    )
    style.map(
        "Command.TEntry",
        fieldbackground=[("focus", colors["muted"])],
    )

    style.configure(
        "Treeview",
        background=colors["panel"],
        fieldbackground=colors["panel"],
        foreground=colors["text"],
        bordercolor=colors["muted"],
        rowheight=26,
    )
    style.map(
        "Treeview",
        background=[("selected", colors["accent"]), ("!focus", colors["panel"])],
        foreground=[("selected", colors["contrast"])],
    )
    style.configure(
        "Treeview.Heading",
        background=colors["muted"],
        foreground=colors["contrast"],
        bordercolor=colors["muted"],
        font=("Segoe UI", 10, "bold"),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", colors["accent_alt"])],
    )

    style.configure(
        "Vertical.TScrollbar",
        background=colors["panel"],
        troughcolor=colors["surface"],
        bordercolor=colors["muted"],
        arrowcolor=colors["contrast"],
    )
