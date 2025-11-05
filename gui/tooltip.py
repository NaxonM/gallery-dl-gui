from __future__ import annotations

import tkinter as tk
from typing import Optional


class Tooltip:
    """Lightweight tooltip helper for Tk/ttk widgets."""

    def __init__(self, widget: tk.Widget, text: str, *, delay_ms: int = 400) -> None:
        self.widget = widget
        self.text = text
        self.delay_ms = delay_ms
        self._tip_window: Optional[tk.Toplevel] = None
        self._after_id: Optional[str] = None

        self.widget.bind("<Enter>", self._schedule)
        self.widget.bind("<Leave>", self._hide)
        self.widget.bind("<ButtonPress>", self._hide)

    def _schedule(self, event: tk.Event) -> None:
        self._cancel()
        self._after_id = self.widget.after(self.delay_ms, lambda: self._show(event))

    def _show(self, event: tk.Event) -> None:
        if self._tip_window is not None:
            return
        x = self.widget.winfo_rootx() + 12
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4

        tip = tk.Toplevel(self.widget)
        tip.wm_overrideredirect(True)
        tip.wm_geometry(f"+{x}+{y}")

        label = tk.Label(
            tip,
            text=self.text,
            justify="left",
            background="#2E3440",
            foreground="#ECEFF4",
            relief="solid",
            borderwidth=1,
            padx=8,
            pady=4,
            wraplength=320,
        )
        label.pack()
        self._tip_window = tip

    def _hide(self, _event: tk.Event) -> None:
        self._cancel()
        if self._tip_window is not None:
            self._tip_window.destroy()
            self._tip_window = None

    def _cancel(self) -> None:
        if self._after_id is not None:
            self.widget.after_cancel(self._after_id)
            self._after_id = None


def add_tooltip(widget: tk.Widget, text: str, *, delay_ms: int = 400) -> Tooltip:
    """Attach a tooltip to *widget* and return the helper instance."""

    return Tooltip(widget, text, delay_ms=delay_ms)
