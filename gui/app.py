"""Tkinter-based GUI front-end for gallery-dl."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Dict, List

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .controller import ControllerEvent, GalleryDLController
from .dialogs import (
    AdvancedFlagsDialog,
    AuthenticationDialog,
    LoggingDialog,
    RateRetryDialog,
)
from .layout import build_layout
from .menu import build_menubar
from .options import DownloadOptions
from .queue_view import QueueView
from .status import apply_status_color, create_status_palette
from .theme import configure_theme, get_nord_colors
from .tooltip import add_tooltip
from .preferences import load_preferences, save_preferences


FlagItem = tuple[str, tk.BooleanVar, str]


class GalleryDLApp(ttk.Frame):
    """Tkinter application frame wrapping gallery-dl CLI."""

    # pylint: disable=too-many-ancestors,too-many-instance-attributes

    def __init__(self, root: tk.Tk) -> None:
        super().__init__(root, padding=12)
        self.root = root
        self.root.title("gallery-dl GUI")

        self.controller = GalleryDLController()
        self.style = ttk.Style()
        self._tooltips: List[object] = []

        self.colors: Dict[str, str] = get_nord_colors()
        self.status_palette: Dict[str, str] = create_status_palette(self.colors)

        self.url_input: tk.Text | None = None
        self.queue_tree: ttk.Treeview | None = None
        self.output_box: tk.Text | None = None
        self.run_button: ttk.Button | None = None
        self.stop_button: ttk.Button | None = None
        self.status_label: tk.Label | None = None
        self.queue_view: QueueView | None = None
        self.rate_retry_dialog: RateRetryDialog | None = None
        self.auth_dialog: AuthenticationDialog | None = None
        self.flags_badge: ttk.Label | None = None
        self.logging_badge: ttk.Label | None = None
        self.rate_retry_badge: ttk.Label | None = None
        self.auth_badge: ttk.Label | None = None

        configure_theme(self.style, self.colors)
        self.root.configure(background=self.colors["bg"])
        self.root.minsize(840, 540)
        self.configure(style="Main.TFrame")

        self._initialize_variables()
        self._configure_variable_traces()
        self._load_preferences()

        flag_items = self._build_flag_items()
        self._initialize_dialogs(flag_items)

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        build_menubar(self)
        build_layout(self)
        assert self.url_input is not None
        assert self.queue_tree is not None
        assert self.output_box is not None
        assert self.run_button is not None
        assert self.stop_button is not None
        assert self.status_label is not None

        self.queue_view = QueueView(self)
        self.queue_view.stretch_columns()
        self._update_command_preview()
        self._poll_output()
        self.queue_view.refresh(self.controller.get_jobs())
        self._update_flags_summary()
        self._update_logging_summary()
        self._update_rate_retry_summary()
        self._update_auth_summary()
        self._set_running_ui(False)
        apply_status_color(self, self.status_var.get())

    # Interaction helpers --------------------------------------------
    def _initialize_variables(self) -> None:
        self.url_var = tk.StringVar()
        self.directory_var = tk.StringVar()
        self.config_var = tk.StringVar()
        self.archive_var = tk.StringVar()
        self.simulate_var = tk.BooleanVar()
        self.write_metadata_var = tk.BooleanVar()
        self.skip_config_var = tk.BooleanVar()

        self.command_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")
        self.flags_summary_var = tk.StringVar(value="Flags: none")
        self.logging_summary_var = tk.StringVar(value="Logging: off")
        self.rate_retry_summary_var = tk.StringVar(value="Rate/Retry: default")
        self.auth_summary_var = tk.StringVar(value="Auth: off")

        self.quiet_var = tk.BooleanVar()
        self.verbose_var = tk.BooleanVar()
        self.get_urls_var = tk.BooleanVar()
        self.dump_json_var = tk.BooleanVar()
        self.write_tags_var = tk.BooleanVar()
        self.write_pages_var = tk.BooleanVar()
        self.no_part_var = tk.BooleanVar()
        self.no_download_var = tk.BooleanVar()
        self.error_file_var = tk.StringVar()
        self.write_log_var = tk.StringVar()
        self.retries_var = tk.StringVar()
        self.sleep_var = tk.StringVar()
        self.limit_rate_var = tk.StringVar()
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.use_netrc_var = tk.BooleanVar()
        self.cookies_var = tk.StringVar()

    def _configure_variable_traces(self) -> None:
        for var in (
            self.directory_var,
            self.config_var,
            self.archive_var,
            self.simulate_var,
            self.write_metadata_var,
            self.skip_config_var,
        ):
            var.trace_add("write", self._on_command_inputs_changed)

        for var in (
            self.quiet_var,
            self.verbose_var,
            self.get_urls_var,
            self.dump_json_var,
            self.write_tags_var,
            self.write_pages_var,
            self.no_part_var,
            self.no_download_var,
        ):
            var.trace_add("write", self._on_advanced_flags_changed)

        for var in (self.error_file_var, self.write_log_var):
            var.trace_add("write", self._on_logging_changed)

        for var in (self.retries_var, self.sleep_var, self.limit_rate_var):
            var.trace_add("write", self._on_rate_retry_changed)

        for var in (self.username_var, self.password_var, self.cookies_var):
            var.trace_add("write", self._on_auth_changed)
        self.use_netrc_var.trace_add("write", self._on_auth_changed)

    def _load_preferences(self) -> None:
        data = load_preferences()
        if not data:
            return

        def _set(target: tk.Variable, value: object) -> None:
            if isinstance(target, tk.BooleanVar):
                target.set(bool(value))
            else:
                text = "" if value is None else str(value)
                target.set(text)

        _set(self.retries_var, data.get("retries"))
        _set(self.sleep_var, data.get("sleep_interval"))
        _set(self.limit_rate_var, data.get("limit_rate"))
        _set(self.username_var, data.get("username"))
        # Passwords are intentionally not persisted.
        _set(self.cookies_var, data.get("cookies_path"))
        _set(self.use_netrc_var, data.get("use_netrc"))

    def _save_preferences(self) -> None:
        payload = {
            "retries": self.retries_var.get().strip(),
            "sleep_interval": self.sleep_var.get().strip(),
            "limit_rate": self.limit_rate_var.get().strip(),
            "username": self.username_var.get().strip(),
            "cookies_path": self.cookies_var.get().strip(),
            "use_netrc": bool(self.use_netrc_var.get()),
        }
        save_preferences(payload)

    def _build_flag_items(self) -> list[FlagItem]:
        return [
            (
                "Quiet mode (--quiet)",
                self.quiet_var,
                "Suppress non-error output for quieter logs.",
            ),
            (
                "Verbose logging (--verbose)",
                self.verbose_var,
                "Print extra debugging details from gallery-dl.",
            ),
            (
                "Print URLs (--get-urls)",
                self.get_urls_var,
                "Show resolved download URLs instead of saving files.",
            ),
            (
                "Dump JSON (--dump-json)",
                self.dump_json_var,
                "Output gallery JSON data rather than downloading.",
            ),
            (
                "Write tags (--write-tags)",
                self.write_tags_var,
                "Store extracted tags alongside downloads in text files.",
            ),
            (
                "Write pages (--write-pages)",
                self.write_pages_var,
                "Save intermediary web pages for debugging issues.",
            ),
            (
                "Disable .part files (--no-part)",
                self.no_part_var,
                "Write output directly without temporary .part files.",
            ),
            (
                "Skip downloads (--no-download)",
                self.no_download_var,
                "Process metadata but do not download any files.",
            ),
        ]

    def _initialize_dialogs(self, flag_items: list[FlagItem]) -> None:
        self.flags_dialog = AdvancedFlagsDialog(
            parent=self,
            colors=self.colors,
            flag_items=flag_items,
            add_tooltip=self._add_tooltip,
            on_close=self._update_flags_summary,
        )

        self.logging_dialog = LoggingDialog(
            parent=self,
            colors=self.colors,
            error_var=self.error_file_var,
            log_var=self.write_log_var,
            select_error=self._choose_error_file,
            select_log=self._choose_log_file,
            add_tooltip=self._add_tooltip,
            on_close=self._update_logging_summary,
        )

        self.rate_retry_dialog = RateRetryDialog(
            parent=self,
            colors=self.colors,
            retries_var=self.retries_var,
            sleep_var=self.sleep_var,
            limit_rate_var=self.limit_rate_var,
            add_tooltip=self._add_tooltip,
            on_close=self._update_rate_retry_summary,
        )

        self.auth_dialog = AuthenticationDialog(
            parent=self,
            colors=self.colors,
            username_var=self.username_var,
            password_var=self.password_var,
            netrc_var=self.use_netrc_var,
            cookies_var=self.cookies_var,
            select_cookies=self._choose_cookies_file,
            clear_cookies=self._clear_cookies_file,
            add_tooltip=self._add_tooltip,
            on_close=self._update_auth_summary,
        )

    def _on_command_inputs_changed(self, *_args: object) -> None:
        self._update_command_preview()

    def _on_advanced_flags_changed(self, *_args: object) -> None:
        self._update_command_preview()
        self._update_flags_summary()

    def _on_logging_changed(self, *_args: object) -> None:
        self._update_command_preview()
        self._update_logging_summary()

    def _on_rate_retry_changed(self, *_args: object) -> None:
        self._update_command_preview()
        self._update_rate_retry_summary()

    def _on_auth_changed(self, *_args: object) -> None:
        self._update_command_preview()
        self._update_auth_summary()

    def _add_tooltip(self, widget: tk.Widget, text: str) -> None:
        if not text:
            return
        self._tooltips.append(add_tooltip(widget, text))

    def _sync_text(self, widget: tk.Text, target: tk.StringVar) -> None:
        target.set(widget.get("1.0", "end").strip())
        widget.edit_modified(False)
        if target is self.url_var:
            self._update_command_preview()

    def _choose_directory(self) -> None:
        directory = filedialog.askdirectory(title="Select output directory")
        if directory:
            self.directory_var.set(directory)

    def _choose_config(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select gallery-dl config",
            filetypes=[("JSON files", "*.json"), ("All files", "*")],
        )
        if file_path:
            self.config_var.set(file_path)

    def _choose_error_file(self) -> None:
        file_path = filedialog.asksaveasfilename(
            title="Select error file",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*")],
        )
        if file_path:
            self.error_file_var.set(file_path)

    def _choose_log_file(self) -> None:
        file_path = filedialog.asksaveasfilename(
            title="Select log file",
            defaultextension=".log",
            filetypes=[("Log files", "*.log"), ("Text files", "*.txt"), ("All files", "*")],
        )
        if file_path:
            self.write_log_var.set(file_path)

    def _choose_cookies_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select cookies file",
            filetypes=[
                ("Cookies files", "*.txt *.cookies *.json"),
                ("All files", "*"),
            ],
        )
        if file_path:
            self.cookies_var.set(file_path)

    def _clear_cookies_file(self) -> None:
        self.cookies_var.set("")

    def _choose_archive(self) -> None:
        file_path = filedialog.asksaveasfilename(
            title="Select/enter archive path",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*")],
        )
        if file_path:
            self.archive_var.set(file_path)

    def _start_download(self) -> None:
        if self.url_input is None:
            return
        self._sync_text(self.url_input, self.url_var)
        urls = self._collect_urls()
        if not urls:
            messagebox.showerror("gallery-dl", "Please enter at least one URL.")
            self._update_status("Ready")
            return

        options = self._gather_options()

        try:
            jobs = self.controller.enqueue(urls, options)
        except ValueError as exc:
            messagebox.showerror("gallery-dl", str(exc))
            self._update_status("Ready")
            return
        except RuntimeError as exc:
            messagebox.showerror("gallery-dl", str(exc))
            self._update_status("Ready")
            return

        if not jobs:
            return

        self._update_status(f"Queued {len(jobs)} job(s)")
        self._clear_urls(update_status=False)
        self._update_command_preview()
        if self.queue_view is not None:
            self.queue_view.refresh(self.controller.get_jobs())

    def _poll_output(self) -> None:
        for event in self.controller.consume_available_output():
            self._handle_controller_event(event)
        self.after(100, self._poll_output)

    def _handle_controller_event(self, event: ControllerEvent) -> None:
        handlers = {
            "line": self._handle_event_line,
            "jobs-queued": self._handle_event_jobs_queued,
            "job-started": self._handle_event_job_started,
            "job-finished": self._handle_event_job_finished,
            "job-error": self._handle_event_job_error,
            "job-cancel-requested": self._handle_event_cancel_requested,
            "job-cancelled": self._handle_event_job_cancelled,
            "queue-empty": self._handle_event_queue_empty,
        }
        handler = handlers.get(event.event, self._handle_event_default)
        handler(event)
        if event.event != "line" and self.queue_view is not None:
            self.queue_view.refresh(self.controller.get_jobs())

    def _handle_event_line(self, event: ControllerEvent) -> None:
        if event.text:
            self._log(event.text)

    def _handle_event_jobs_queued(self, event: ControllerEvent) -> None:
        if event.text:
            self._log(event.text + "\n")
        payload = event.data or {}
        urls = payload.get("urls", [])
        job_ids = payload.get("job_ids", [])
        if urls:
            summary_lines = []
            if job_ids:
                summary_lines = [
                    f"  #{jid}: {url}" for jid, url in zip(job_ids, urls)
                ]
            else:
                summary_lines = [f"  {url}" for url in urls]
            self._log("\n".join(summary_lines) + "\n")
        self._update_status(event.text or "Jobs queued")
        self._update_command_preview()

    def _handle_event_job_started(self, event: ControllerEvent) -> None:
        self._set_running_ui(True)
        if event.text:
            self.command_var.set(event.text)
            self._log(f"\nStarting job #{event.job_id}: {event.text}\n")
        else:
            self._log(f"\nStarting job #{event.job_id}\n")
        self._update_status(f"Running job #{event.job_id}")

    def _handle_event_job_finished(self, event: ControllerEvent) -> None:
        exit_code = None
        if event.data:
            exit_code = event.data.get("exit_code")
        if exit_code == 0:
            self._update_status(f"Job #{event.job_id} completed")
        elif exit_code is None:
            self._update_status(f"Job #{event.job_id} finished")
        else:
            self._update_status(f"Job #{event.job_id} failed (exit {exit_code})")
        exit_label = exit_code if exit_code is not None else "unknown"
        self._log(f"Job #{event.job_id} finished with exit code {exit_label}\n")
        self._update_command_preview()

    def _handle_event_job_error(self, event: ControllerEvent) -> None:
        self._update_status(f"Job #{event.job_id} error")
        if event.text:
            self._log(event.text + "\n")
        self._update_command_preview()

    def _handle_event_cancel_requested(self, event: ControllerEvent) -> None:
        self._update_status("Stopping downloads...")
        if event.text:
            self._log(event.text + "\n")

    def _handle_event_job_cancelled(self, event: ControllerEvent) -> None:
        self._update_status(f"Job #{event.job_id} cancelled")
        self._log(f"Job #{event.job_id} cancelled\n")
        self._update_command_preview()

    def _handle_event_queue_empty(self, _event: ControllerEvent) -> None:
        self._set_running_ui(False)
        if "Running" in self.status_var.get() or "Stopping" in self.status_var.get():
            self._update_status("Ready")
        self._update_command_preview()

    def _handle_event_default(self, event: ControllerEvent) -> None:
        if event.text:
            self._log(event.text + "\n")

    def _set_running_ui(self, running: bool) -> None:
        if self.run_button is None or self.stop_button is None:
            return
        self.run_button.state(["!disabled"])
        if running:
            self.stop_button.state(["!disabled"])
        else:
            self.stop_button.state(["disabled"])

    def _collect_urls(self) -> List[str]:
        return [line.strip() for line in self.url_var.get().splitlines() if line.strip()]

    def _gather_options(self) -> DownloadOptions:
        return DownloadOptions(
            directory=self.directory_var.get().strip(),
            config_path=self.config_var.get().strip(),
            archive_path=self.archive_var.get().strip(),
            simulate=self.simulate_var.get(),
            write_metadata=self.write_metadata_var.get(),
            skip_config=self.skip_config_var.get(),
            quiet=self.quiet_var.get(),
            verbose=self.verbose_var.get(),
            get_urls=self.get_urls_var.get(),
            dump_json=self.dump_json_var.get(),
            write_tags=self.write_tags_var.get(),
            write_pages=self.write_pages_var.get(),
            no_part=self.no_part_var.get(),
            no_download=self.no_download_var.get(),
            error_file=self.error_file_var.get().strip(),
            write_log=self.write_log_var.get().strip(),
            retries=self.retries_var.get().strip(),
            sleep_interval=self.sleep_var.get().strip(),
            limit_rate=self.limit_rate_var.get().strip(),
            use_netrc=self.use_netrc_var.get(),
            cookies_path=self.cookies_var.get().strip(),
            username=self.username_var.get().strip(),
            password=self.password_var.get(),
        )

    def _update_command_preview(self) -> None:
        running_job = self.controller.get_current_job()
        if running_job:
            command_list = running_job.command or [
                sys.executable or "python",
                "-m",
                "gallery_dl",
                *running_job.options.to_args(),
                running_job.url,
            ]
            self.command_var.set(" ".join(command_list))
            return

        python_exec = sys.executable or "python"
        queued_job = self.controller.peek_next_job()
        if queued_job:
            command = [
                python_exec,
                "-m",
                "gallery_dl",
                *queued_job.options.to_args(),
                queued_job.url,
            ]
        else:
            options = self._gather_options()
            urls = self._collect_urls()
            command = [
                python_exec,
                "-m",
                "gallery_dl",
                *options.to_args(),
                *(urls or ["<urls>"]),
            ]
        self.command_var.set(" ".join(command))

    def _stop_download(self) -> None:
        if not self.controller.is_running():
            return
        self.controller.stop()
        if self.stop_button is not None:
            self.stop_button.state(["disabled"])
        self._update_status("Stopping downloads...")

    def _clear_log(self) -> None:
        if self.output_box is None:
            return
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.configure(state="disabled")
        self._update_status("Log cleared")

    def _load_urls_file(self) -> None:
        if self.url_input is None:
            return
        file_path = filedialog.askopenfilename(
            title="Load URLs from file",
            filetypes=[("Text files", "*.txt"), ("All files", "*")],
        )
        if not file_path:
            return
        try:
            content = Path(file_path).read_text(encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("gallery-dl", f"Failed to read file: {exc}")
            return
        self.url_input.delete("1.0", "end")
        self.url_input.insert("end", content)
        self._sync_text(self.url_input, self.url_var)
        self._update_command_preview()
        self._update_status(f"Loaded URLs from {Path(file_path).name}")

    def _paste_urls(self) -> None:
        if self.url_input is None:
            return
        try:
            content = self.root.clipboard_get()
        except tk.TclError:
            self._update_status("Clipboard is empty")
            return

        content = content.strip()
        if not content:
            self._update_status("Clipboard is empty")
            return

        existing = self.url_input.get("1.0", "end-1c").strip()
        if existing:
            self.url_input.insert("end", "\n" + content)
        else:
            self.url_input.insert("end", content)

        self._sync_text(self.url_input, self.url_var)
        self._update_command_preview()
        self._update_status("Pasted URLs from clipboard")

    def _clear_urls(self, update_status: bool = True) -> None:
        if self.url_input is None:
            return
        self.url_input.delete("1.0", "end")
        self.url_var.set("")
        self._update_command_preview()
        if update_status:
            self._update_status("URL input cleared")

    def _save_output(self) -> None:
        file_path = filedialog.asksaveasfilename(
            title="Save log as",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*")],
        )
        if not file_path:
            return
        if self.output_box is None:
            return
        content = self.output_box.get("1.0", "end-1c")
        try:
            Path(file_path).write_text(content, encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("gallery-dl", f"Failed to save log: {exc}")
            return
        self._update_status(f"Saved log to {Path(file_path).name}")

    def _open_directory(self) -> None:
        directory = self.directory_var.get().strip()
        if not directory:
            messagebox.showinfo("gallery-dl", "Set an output directory first.")
            return
        path = Path(directory)
        if not path.exists():
            messagebox.showerror("gallery-dl", "Selected directory does not exist.")
            return
        try:
            os.startfile(path)  # type: ignore[attr-defined]
        except OSError as exc:
            messagebox.showerror("gallery-dl", f"Could not open directory: {exc}")

    def _update_status(self, text: str) -> None:
        self.status_var.set(text)
        apply_status_color(self, text)

    def _update_flags_summary(self) -> None:
        mapping = [
            ("quiet", self.quiet_var.get()),
            ("verbose", self.verbose_var.get()),
            ("get-urls", self.get_urls_var.get()),
            ("dump-json", self.dump_json_var.get()),
            ("write-tags", self.write_tags_var.get()),
            ("write-pages", self.write_pages_var.get()),
            ("no-part", self.no_part_var.get()),
            ("no-download", self.no_download_var.get()),
        ]
        active = [label for label, enabled in mapping if enabled]
        self.flags_summary_var.set(
            "Flags: " + (", ".join(active) if active else "none")
        )
        self._update_badge(self.flags_badge, bool(active))

    def _update_logging_summary(self) -> None:
        error_path = self.error_file_var.get().strip()
        log_path = self.write_log_var.get().strip()
        parts = []
        if error_path:
            parts.append("errors")
        if log_path:
            parts.append("log")
        summary = "Logging: "
        summary += ", ".join(parts) if parts else "off"
        self.logging_summary_var.set(summary)
        self._update_badge(self.logging_badge, bool(parts))

    def _update_rate_retry_summary(self) -> None:
        retries = self.retries_var.get().strip()
        sleep_value = self.sleep_var.get().strip()
        limit_value = self.limit_rate_var.get().strip()
        parts = []
        if retries:
            parts.append(f"retries {retries}")
        if sleep_value:
            parts.append(f"sleep {sleep_value}")
        if limit_value:
            parts.append(f"rate {limit_value}")
        summary = "Rate/Retry: "
        summary += ", ".join(parts) if parts else "default"
        self.rate_retry_summary_var.set(summary)
        self._update_badge(self.rate_retry_badge, bool(parts))

    def _update_auth_summary(self) -> None:
        username = self.username_var.get().strip()
        cookies = self.cookies_var.get().strip()
        netrc = self.use_netrc_var.get()
        parts = []
        if username:
            parts.append(f"user {username}")
        if cookies:
            parts.append("cookies")
        if netrc:
            parts.append("netrc")
        summary = "Auth: "
        summary += ", ".join(parts) if parts else "off"
        self.auth_summary_var.set(summary)
        self._update_badge(self.auth_badge, bool(parts))

    def _update_badge(self, badge: ttk.Label | None, active: bool) -> None:
        if badge is None:
            return
        badge.configure(style="BadgeActive.TLabel" if active else "Badge.TLabel")


    def _show_about(self) -> None:
        messagebox.showinfo(
            "About gallery-dl GUI",
            "Simple wrapper around gallery-dl with quality-of-life extras.",
        )

    def _on_close(self) -> None:
        if self.controller.is_running():
            if not messagebox.askyesno(
                "gallery-dl",
                "A download is currently running. Quit anyway?",
            ):
                return
            self.controller.stop()
        self._save_preferences()
        self.root.destroy()

    def _log(self, text: str) -> None:
        if self.output_box is None:
            return
        self.output_box.configure(state="normal")
        self.output_box.insert("end", text)
        self.output_box.see("end")
        self.output_box.configure(state="disabled")
