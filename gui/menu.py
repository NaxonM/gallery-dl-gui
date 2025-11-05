from __future__ import annotations

import tkinter as tk
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .app import GalleryDLApp


def build_menubar(app: "GalleryDLApp") -> None:
    """Create the main application menu bar."""
    menubar = tk.Menu(app.root)

    file_menu = tk.Menu(menubar, tearoff=0)
    file_menu.add_command(label="Load URLs from file...", command=app._load_urls_file)
    file_menu.add_command(label="Save log as...", command=app._save_output)
    file_menu.add_separator()
    file_menu.add_command(label="Exit", command=app._on_close)
    menubar.add_cascade(label="File", menu=file_menu)

    help_menu = tk.Menu(menubar, tearoff=0)
    help_menu.add_command(label="About", command=app._show_about)
    menubar.add_cascade(label="Help", menu=help_menu)

    app.root.config(menu=menubar)
