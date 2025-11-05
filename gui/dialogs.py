from __future__ import annotations

from typing import Callable, Mapping, Optional, Sequence, Tuple

import tkinter as tk
from tkinter import messagebox, ttk

FlagEntry = Tuple[str, tk.BooleanVar, str]
TooltipFunc = Callable[[tk.Widget, str], None]


class AdvancedFlagsDialog:
    """Modal dialog exposing additional gallery-dl flag toggles."""

    def __init__(
        self,
        parent: tk.Widget,
        colors: Mapping[str, str],
        flag_items: Sequence[FlagEntry],
        add_tooltip: TooltipFunc,
        on_close: Optional[Callable[[], None]] = None,
    ) -> None:
        self.parent = parent
        self.colors = colors
        self.flag_items = list(flag_items)
        self.add_tooltip = add_tooltip
        self.on_close = on_close
        self.window: Optional[tk.Toplevel] = None

    def open(self) -> None:
        if self.window and self.window.winfo_exists():
            self.window.lift()
            self.window.focus_force()
            return

        dialog = tk.Toplevel(self.parent)
        self.window = dialog
        dialog.title("Advanced Options")
        dialog.configure(background=self.colors.get("surface", "#2E3440"))
        dialog.transient(self.parent.winfo_toplevel())
        dialog.resizable(False, False)
        dialog.grab_set()
        dialog.protocol("WM_DELETE_WINDOW", self.close)

        container = ttk.Frame(dialog, padding=16, style="Surface.TFrame")
        container.grid(column=0, row=0, sticky="nsew")
        container.columnconfigure(0, weight=1)
        container.columnconfigure(1, weight=1)

        for idx, (label_text, variable, tip) in enumerate(self.flag_items):
            column = idx % 2
            row = idx // 2
            checkbox = ttk.Checkbutton(container, text=label_text, variable=variable)
            checkbox.grid(column=column, row=row, sticky="w", padx=(0, 12), pady=(0, 8))
            self.add_tooltip(checkbox, tip)

        rows = (len(self.flag_items) + 1) // 2
        button_bar = ttk.Frame(container, style="Surface.TFrame")
        button_bar.grid(column=0, row=rows, columnspan=2, sticky="ew", pady=(8, 0))
        button_bar.columnconfigure(0, weight=1)
        ttk.Button(
            button_bar,
            text="Close",
            command=self.close,
            style="Secondary.TButton",
        ).grid(column=0, row=0, sticky="e")

    def close(self) -> None:
        if not self.window:
            return
        window = self.window
        self.window = None
        try:
            window.grab_release()
        except tk.TclError:
            pass
        window.destroy()
        if self.on_close:
            self.on_close()


class LoggingDialog:
    """Modal dialog for configuring gallery-dl logging destinations."""

    def __init__(
        self,
        parent: tk.Widget,
        colors: Mapping[str, str],
        error_var: tk.StringVar,
        log_var: tk.StringVar,
        select_error: Callable[[], None],
        select_log: Callable[[], None],
        add_tooltip: TooltipFunc,
        on_close: Optional[Callable[[], None]] = None,
    ) -> None:
        self.parent = parent
        self.colors = colors
        self.error_var = error_var
        self.log_var = log_var
        self.select_error = select_error
        self.select_log = select_log
        self.add_tooltip = add_tooltip
        self.on_close = on_close
        self.window: Optional[tk.Toplevel] = None

    def open(self) -> None:
        if self.window and self.window.winfo_exists():
            self.window.lift()
            self.window.focus_force()
            return

        dialog = tk.Toplevel(self.parent)
        self.window = dialog
        dialog.title("Logging Options")
        dialog.configure(background=self.colors.get("surface", "#2E3440"))
        dialog.transient(self.parent.winfo_toplevel())
        dialog.resizable(False, False)
        dialog.grab_set()
        dialog.protocol("WM_DELETE_WINDOW", self.close)

        container = ttk.Frame(dialog, padding=16, style="Surface.TFrame")
        container.grid(column=0, row=0, sticky="nsew")
        container.columnconfigure(0, weight=0)
        container.columnconfigure(1, weight=1)
        container.columnconfigure(2, weight=0)

        intro = ttk.Label(
            container,
            text="Select optional output files for gallery-dl error and general logging.",
        )
        intro.grid(column=0, row=0, columnspan=3, sticky="w", pady=(0, 12))
        self.add_tooltip(
            intro,
            "Configure logging destinations to capture diagnostics without cluttering the main window.",
        )

        ttk.Label(container, text="Error file (--error-file)").grid(column=0, row=1, sticky="w")
        error_row = ttk.Frame(container, style="Surface.TFrame")
        error_row.grid(column=0, row=2, columnspan=3, sticky="ew", pady=(4, 12))
        error_row.columnconfigure(0, weight=1)
        error_entry = ttk.Entry(error_row, textvariable=self.error_var, style="Input.TEntry")
        error_entry.grid(column=0, row=0, sticky="ew")
        self.add_tooltip(
            error_entry,
            "Store URLs that failed to download so you can retry them later.",
        )
        ttk.Button(
            error_row,
            text="Browse...",
            command=self._browse_error,
            style="Secondary.TButton",
        ).grid(column=1, row=0, padx=(8, 0))
        ttk.Button(
            error_row,
            text="Clear",
            command=self._clear_error,
            style="Secondary.TButton",
        ).grid(column=2, row=0, padx=(8, 0))

        ttk.Label(container, text="Log file (--write-log)").grid(column=0, row=3, sticky="w")
        log_row = ttk.Frame(container, style="Surface.TFrame")
        log_row.grid(column=0, row=4, columnspan=3, sticky="ew", pady=(4, 12))
        log_row.columnconfigure(0, weight=1)
        log_entry = ttk.Entry(log_row, textvariable=self.log_var, style="Input.TEntry")
        log_entry.grid(column=0, row=0, sticky="ew")
        self.add_tooltip(
            log_entry,
            "Capture the full gallery-dl console output to a file for later review.",
        )
        ttk.Button(
            log_row,
            text="Browse...",
            command=self._browse_log,
            style="Secondary.TButton",
        ).grid(column=1, row=0, padx=(8, 0))
        ttk.Button(
            log_row,
            text="Clear",
            command=self._clear_log,
            style="Secondary.TButton",
        ).grid(column=2, row=0, padx=(8, 0))

        button_bar = ttk.Frame(container, style="Surface.TFrame")
        button_bar.grid(column=0, row=5, columnspan=3, sticky="ew")
        button_bar.columnconfigure(0, weight=1)
        ttk.Button(
            button_bar,
            text="Close",
            command=self.close,
            style="Secondary.TButton",
        ).grid(column=0, row=0, sticky="e")

    def close(self) -> None:
        if not self.window:
            return
        window = self.window
        self.window = None
        try:
            window.grab_release()
        except tk.TclError:
            pass
        window.destroy()
        if self.on_close:
            self.on_close()

    def _browse_error(self) -> None:
        self.select_error()

    def _browse_log(self) -> None:
        self.select_log()

    def _clear_error(self) -> None:
        self.error_var.set("")

    def _clear_log(self) -> None:
        self.log_var.set("")


class RateRetryDialog:
    """Dialog for throttling and retry behaviour flags."""

    def __init__(
        self,
        parent: tk.Widget,
        colors: Mapping[str, str],
        retries_var: tk.StringVar,
        sleep_var: tk.StringVar,
        limit_rate_var: tk.StringVar,
        add_tooltip: TooltipFunc,
        on_close: Optional[Callable[[], None]] = None,
    ) -> None:
        self.parent = parent
        self.colors = colors
        self.retries_var = retries_var
        self.sleep_var = sleep_var
        self.limit_rate_var = limit_rate_var
        self.add_tooltip = add_tooltip
        self.on_close = on_close
        self.window: Optional[tk.Toplevel] = None

    def open(self) -> None:
        if self.window and self.window.winfo_exists():
            self.window.lift()
            self.window.focus_force()
            return

        dialog = tk.Toplevel(self.parent)
        self.window = dialog
        dialog.title("Rate & Retry")
        dialog.configure(background=self.colors.get("surface", "#2E3440"))
        dialog.transient(self.parent.winfo_toplevel())
        dialog.resizable(False, False)
        dialog.grab_set()
        dialog.protocol("WM_DELETE_WINDOW", self._request_close)

        container = ttk.Frame(dialog, padding=16, style="Surface.TFrame")
        container.grid(column=0, row=0, sticky="nsew")
        container.columnconfigure(1, weight=1)

        intro = ttk.Label(
            container,
            text=(
                "Tune retry behaviour and polite throttling. Leave fields blank "
                "to keep gallery-dl defaults."
            ),
            wraplength=360,
            justify="left",
        )
        intro.grid(column=0, row=0, columnspan=2, sticky="w", pady=(0, 12))
        self.add_tooltip(
            intro,
            "Use these knobs to avoid hammering hosts: retries guard against transient"
            " failures while sleep and rate limit slow requests down.",
        )

        ttk.Label(container, text="Retries (--retries)").grid(column=0, row=1, sticky="w")
        retries_entry = ttk.Entry(container, textvariable=self.retries_var, style="Input.TEntry")
        retries_entry.grid(column=1, row=1, sticky="ew", pady=(0, 8))
        self.add_tooltip(
            retries_entry,
            "Number of retry attempts per item. Use 0 to disable retries entirely.",
        )

        ttk.Label(container, text="Delay (--sleep)").grid(column=0, row=2, sticky="w")
        sleep_entry = ttk.Entry(container, textvariable=self.sleep_var, style="Input.TEntry")
        sleep_entry.grid(column=1, row=2, sticky="ew", pady=(0, 8))
        self.add_tooltip(
            sleep_entry,
            "Seconds to wait between requests. Supply a single value or a 'min,max' range.",
        )

        ttk.Label(container, text="Limit rate (--limit-rate)").grid(column=0, row=3, sticky="w")
        limit_entry = ttk.Entry(container, textvariable=self.limit_rate_var, style="Input.TEntry")
        limit_entry.grid(column=1, row=3, sticky="ew", pady=(0, 8))
        self.add_tooltip(
            limit_entry,
            "Throttle download speed, e.g. '500K' or '2M'. Suffix with '/s' if desired.",
        )

        button_bar = ttk.Frame(container, style="Surface.TFrame")
        button_bar.grid(column=0, row=4, columnspan=2, sticky="ew")
        button_bar.columnconfigure(0, weight=1)
        ttk.Button(
            button_bar,
            text="Reset",
            command=self._reset,
            style="Secondary.TButton",
        ).grid(column=0, row=0, sticky="w")
        ttk.Button(
            button_bar,
            text="Close",
            command=self._request_close,
            style="Secondary.TButton",
        ).grid(column=1, row=0, sticky="e")

    def close(self) -> None:
        if not self.window:
            return
        window = self.window
        self.window = None
        try:
            window.grab_release()
        except tk.TclError:
            pass
        window.destroy()
        if self.on_close:
            self.on_close()

    def _reset(self) -> None:
        self.retries_var.set("")
        self.sleep_var.set("")
        self.limit_rate_var.set("")

    def _request_close(self) -> None:
        if self._normalize_inputs():
            self.close()

    def _normalize_inputs(self) -> bool:
        retries = self.retries_var.get().strip()
        if retries:
            try:
                value = int(retries)
            except ValueError:
                self._show_warning("Retries must be a non-negative integer.")
                return False
            if value < 0:
                self._show_warning("Retries must not be negative.")
                return False
            self.retries_var.set(str(value))

        sleep_value = self.sleep_var.get().strip()
        if sleep_value:
            normalized_parts = []
            for part in sleep_value.split(","):
                candidate = part.strip()
                if not candidate:
                    self._show_warning("Sleep values must not be empty.")
                    return False
                try:
                    number = float(candidate)
                except ValueError:
                    self._show_warning("Sleep accepts numeric values or ranges like '1,3'.")
                    return False
                if number < 0:
                    self._show_warning("Sleep values must not be negative.")
                    return False
                if number.is_integer():
                    normalized_parts.append(str(int(number)))
                else:
                    normalized_parts.append(str(number))
            self.sleep_var.set(",".join(normalized_parts))

        limit_value = self.limit_rate_var.get().strip()
        if limit_value:
            if " " in limit_value:
                self._show_warning("Limit rate cannot contain spaces.")
                return False
            if limit_value.startswith("-"):
                self._show_warning("Limit rate must be positive.")
                return False
        return True

    @staticmethod
    def _show_warning(message: str) -> None:
        messagebox.showwarning("Rate & Retry", message)


class AuthenticationDialog:
    """Dialog collecting authentication-related options."""

    def __init__(
        self,
        parent: tk.Widget,
        colors: Mapping[str, str],
        username_var: tk.StringVar,
        password_var: tk.StringVar,
        netrc_var: tk.BooleanVar,
        cookies_var: tk.StringVar,
        select_cookies: Callable[[], None],
        clear_cookies: Callable[[], None],
        add_tooltip: TooltipFunc,
        on_close: Optional[Callable[[], None]] = None,
    ) -> None:
        self.parent = parent
        self.colors = colors
        self.username_var = username_var
        self.password_var = password_var
        self.netrc_var = netrc_var
        self.cookies_var = cookies_var
        self.select_cookies = select_cookies
        self.clear_cookies = clear_cookies
        self.add_tooltip = add_tooltip
        self.on_close = on_close
        self.window: Optional[tk.Toplevel] = None

    def open(self) -> None:
        if self.window and self.window.winfo_exists():
            self.window.lift()
            self.window.focus_force()
            return

        dialog = tk.Toplevel(self.parent)
        self.window = dialog
        dialog.title("Authentication")
        dialog.configure(background=self.colors.get("surface", "#2E3440"))
        dialog.transient(self.parent.winfo_toplevel())
        dialog.resizable(False, False)
        dialog.grab_set()
        dialog.protocol("WM_DELETE_WINDOW", self.close)

        container = ttk.Frame(dialog, padding=16, style="Surface.TFrame")
        container.grid(column=0, row=0, sticky="nsew")
        container.columnconfigure(1, weight=1)

        intro = ttk.Label(
            container,
            text=(
                "Provide credentials or supporting files for protected downloads. "
                "Leave fields empty to rely on gallery-dl defaults."
            ),
            wraplength=360,
            justify="left",
        )
        intro.grid(column=0, row=0, columnspan=2, sticky="w", pady=(0, 12))
        self.add_tooltip(
            intro,
            "Credentials entered here are passed directly to gallery-dl when a job starts.",
        )

        ttk.Label(container, text="Username (--username)").grid(column=0, row=1, sticky="w")
        user_entry = ttk.Entry(container, textvariable=self.username_var, style="Input.TEntry")
        user_entry.grid(column=1, row=1, sticky="ew", pady=(0, 8))
        self.add_tooltip(user_entry, "Account username for sites that require authentication.")

        ttk.Label(container, text="Password (--password)").grid(column=0, row=2, sticky="w")
        pass_entry = ttk.Entry(
            container,
            textvariable=self.password_var,
            show="*",
            style="Input.TEntry",
        )
        pass_entry.grid(column=1, row=2, sticky="ew", pady=(0, 8))
        self.add_tooltip(pass_entry, "Password is stored in memory only; it is not saved to disk.")

        netrc = ttk.Checkbutton(
            container,
            text="Use .netrc (--netrc)",
            variable=self.netrc_var,
        )
        netrc.grid(column=0, row=3, columnspan=2, sticky="w", pady=(0, 12))
        self.add_tooltip(
            netrc,
            "Enable lookup of credentials in your standard .netrc configuration file.",
        )

        ttk.Label(container, text="Cookies file (--cookies)").grid(column=0, row=4, sticky="w")
        cookies_row = ttk.Frame(container, style="Surface.TFrame")
        cookies_row.grid(column=0, row=5, columnspan=2, sticky="ew")
        cookies_row.columnconfigure(0, weight=1)
        cookies_entry = ttk.Entry(cookies_row, textvariable=self.cookies_var, style="Input.TEntry")
        cookies_entry.grid(column=0, row=0, sticky="ew")
        self.add_tooltip(
            cookies_entry,
            "Use cookies exported from your browser (Netscape format) for session-based logins.",
        )
        ttk.Button(
            cookies_row,
            text="Browse...",
            command=self.select_cookies,
            style="Secondary.TButton",
        ).grid(column=1, row=0, padx=(8, 0))
        ttk.Button(
            cookies_row,
            text="Clear",
            command=self.clear_cookies,
            style="Secondary.TButton",
        ).grid(column=2, row=0, padx=(8, 0))

        button_bar = ttk.Frame(container, style="Surface.TFrame")
        button_bar.grid(column=0, row=6, columnspan=2, sticky="ew", pady=(12, 0))
        button_bar.columnconfigure(0, weight=1)
        ttk.Button(
            button_bar,
            text="Close",
            command=self.close,
            style="Secondary.TButton",
        ).grid(column=1, row=0, sticky="e")

    def close(self) -> None:
        if not self.window:
            return
        window = self.window
        self.window = None
        try:
            window.grab_release()
        except tk.TclError:
            pass
        window.destroy()
        if self.on_close:
            self.on_close()


__all__ = [
    "AdvancedFlagsDialog",
    "AuthenticationDialog",
    "LoggingDialog",
    "RateRetryDialog",
]
