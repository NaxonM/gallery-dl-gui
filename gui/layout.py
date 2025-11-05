"""Construct the Tkinter layout for the gallery-dl GUI."""

from __future__ import annotations

from typing import TYPE_CHECKING

import tkinter as tk
from tkinter import ttk

from .jobs import JobStatus
from .widgets import configure_text_widget, create_button

if TYPE_CHECKING:
    from .app import GalleryDLApp

# pylint: disable=protected-access,too-many-locals,too-many-statements


def build_layout(app: "GalleryDLApp") -> None:
    """Build all widgets and geometry for the main application window."""
    app.grid(column=0, row=0, sticky="nsew")
    app.root.columnconfigure(0, weight=1)
    app.root.rowconfigure(0, weight=1)

    form = ttk.Frame(app, style="Surface.TFrame")
    form.grid(column=0, row=0, sticky="nsew")
    form.columnconfigure(0, weight=1)
    form.columnconfigure(1, weight=0)
    form.columnconfigure(2, weight=0)
    form.columnconfigure(3, weight=0)
    form.rowconfigure(1, weight=1)

    ttk.Label(form, text="URLs (one per line)").grid(column=0, row=0, sticky="w")
    button_bar = ttk.Frame(form, style="Surface.TFrame")
    button_bar.grid(column=1, row=0, columnspan=3, sticky="e")
    create_button(
        app,
        button_bar,
        text="Paste",
        command=app._paste_urls,
        style="Secondary.TButton",
        column=0,
        tooltip="Append clipboard URLs to the list.",
        padx=(0, 6),
    )
    create_button(
        app,
        button_bar,
        text="Clear",
        command=app._clear_urls,
        style="Secondary.TButton",
        column=1,
        tooltip="Remove all URLs from the input area.",
        padx=(0, 6),
    )
    create_button(
        app,
        button_bar,
        text="Load URLs...",
        command=app._load_urls_file,
        style="Secondary.TButton",
        column=2,
        tooltip="Load URLs from a text file (one per line).",
    )

    app.url_input = tk.Text(form, height=5, width=40)
    app.url_input.grid(column=0, row=1, columnspan=4, sticky="nsew", pady=(0, 8))
    app.url_input.bind(
        "<<Modified>>",
        lambda _evt: app._sync_text(app.url_input, app.url_var),
    )
    configure_text_widget(app.url_input, app)

    ttk.Label(form, text="Output directory").grid(column=0, row=2, sticky="w")
    dir_row = ttk.Frame(form, style="Surface.TFrame")
    dir_row.grid(column=0, row=3, columnspan=4, sticky="ew")
    dir_row.columnconfigure(0, weight=1)
    ttk.Entry(dir_row, textvariable=app.directory_var, style="Input.TEntry").grid(
        column=0, row=0, sticky="ew"
    )
    create_button(
        app,
        dir_row,
        text="Open",
        command=app._open_directory,
        style="Secondary.TButton",
        column=1,
        tooltip="Open the current output directory in Explorer.",
        padx=(8, 0),
    )
    create_button(
        app,
        dir_row,
        text="Browse",
        command=app._choose_directory,
        style="Secondary.TButton",
        column=2,
        tooltip="Pick a destination folder for downloads.",
        padx=(8, 0),
    )

    ttk.Label(form, text="Config file (optional)").grid(
        column=0, row=4, sticky="w", pady=(12, 0)
    )
    config_row = ttk.Frame(form, style="Surface.TFrame")
    config_row.grid(column=0, row=5, columnspan=4, sticky="ew")
    config_row.columnconfigure(0, weight=1)
    ttk.Entry(config_row, textvariable=app.config_var, style="Input.TEntry").grid(
        column=0, row=0, sticky="ew"
    )
    create_button(
        app,
        config_row,
        text="Browse",
        command=app._choose_config,
        style="Secondary.TButton",
        column=1,
        tooltip="Choose a gallery-dl config file to include.",
        padx=(8, 0),
    )

    ttk.Label(form, text="Download archive (optional)").grid(
        column=0, row=6, sticky="w", pady=(12, 0)
    )
    archive_row = ttk.Frame(form, style="Surface.TFrame")
    archive_row.grid(column=0, row=7, columnspan=4, sticky="ew")
    archive_row.columnconfigure(0, weight=1)
    ttk.Entry(archive_row, textvariable=app.archive_var, style="Input.TEntry").grid(
        column=0, row=0, sticky="ew"
    )
    create_button(
        app,
        archive_row,
        text="Browse",
        command=app._choose_archive,
        style="Secondary.TButton",
        column=1,
        tooltip="Select a download archive file to skip URLs seen before.",
        padx=(8, 0),
    )

    options = ttk.Frame(form, style="Surface.TFrame")
    options.grid(column=0, row=8, columnspan=4, sticky="w", pady=(12, 0))
    simulate_cb = ttk.Checkbutton(
        options,
        text="Simulate only (--simulate)",
        variable=app.simulate_var,
    )
    simulate_cb.grid(column=0, row=0, sticky="w")
    app._add_tooltip(
        simulate_cb,
        "Simulate extraction without saving files; useful for previewing results.",
    )

    metadata_cb = ttk.Checkbutton(
        options,
        text="Write metadata (--write-metadata)",
        variable=app.write_metadata_var,
    )
    metadata_cb.grid(column=0, row=1, sticky="w")
    app._add_tooltip(
        metadata_cb,
        "Save a JSON sidecar file with gallery metadata for each download.",
    )

    skip_config_cb = ttk.Checkbutton(
        options,
        text="Skip config (--ignore-config)",
        variable=app.skip_config_var,
    )
    skip_config_cb.grid(column=0, row=2, sticky="w")
    app._add_tooltip(
        skip_config_cb,
        "Ignore gallery-dl configuration files and use only the options provided here.",
    )

    advanced_bar = ttk.Frame(form, style="Surface.TFrame")
    advanced_bar.grid(column=0, row=9, columnspan=4, sticky="ew", pady=(6, 0))
    advanced_bar.columnconfigure(0, weight=0)
    advanced_bar.columnconfigure(1, weight=0)
    advanced_bar.columnconfigure(2, weight=0)
    advanced_bar.columnconfigure(3, weight=0)
    advanced_bar.columnconfigure(4, weight=1)

    create_button(
        app,
        advanced_bar,
        text="Advanced Options...",
        command=app.flags_dialog.open,
        style="Secondary.TButton",
        column=0,
        tooltip=(
            "Open a compact dialog with additional CLI toggles such as quiet "
            "mode and metadata outputs."
        ),
        padx=(0, 8),
    )
    create_button(
        app,
        advanced_bar,
        text="Logging...",
        command=app.logging_dialog.open,
        style="Secondary.TButton",
        column=1,
        tooltip="Configure error and log file outputs without cluttering the main window.",
        padx=(0, 8),
    )
    create_button(
        app,
        advanced_bar,
        text="Rate & Retry...",
        command=app.rate_retry_dialog.open,
        style="Secondary.TButton",
        column=2,
        tooltip="Adjust retries, sleep delays, and bandwidth limits for cautious downloads.",
        padx=(0, 8),
    )
    create_button(
        app,
        advanced_bar,
        text="Authentication...",
        command=app.auth_dialog.open,
        style="Secondary.TButton",
        column=3,
        tooltip="Provide credentials, enable .netrc, or attach a cookies file for private sources.",
    )

    summary_frame = ttk.Frame(advanced_bar, style="Surface.TFrame")
    summary_frame.grid(column=4, row=0, sticky="e")
    summary_frame.columnconfigure(0, weight=0)
    summary_frame.columnconfigure(1, weight=0)
    summary_frame.columnconfigure(2, weight=0)
    summary_frame.columnconfigure(3, weight=0)
    app.flags_badge = ttk.Label(
        summary_frame,
        textvariable=app.flags_summary_var,
        style="Badge.TLabel",
    )
    app.flags_badge.grid(column=0, row=0, padx=(0, 6))
    app.logging_badge = ttk.Label(
        summary_frame,
        textvariable=app.logging_summary_var,
        style="Badge.TLabel",
    )
    app.logging_badge.grid(column=1, row=0, padx=(0, 6))
    app.rate_retry_badge = ttk.Label(
        summary_frame,
        textvariable=app.rate_retry_summary_var,
        style="Badge.TLabel",
    )
    app.rate_retry_badge.grid(column=2, row=0, padx=(0, 6))
    app.auth_badge = ttk.Label(
        summary_frame,
        textvariable=app.auth_summary_var,
        style="Badge.TLabel",
    )
    app.auth_badge.grid(column=3, row=0)

    command_frame = ttk.LabelFrame(app, text="Command preview", style="Card.TLabelframe")
    command_frame.grid(column=0, row=1, sticky="ew", pady=(12, 0))
    command_frame.columnconfigure(0, weight=1)
    ttk.Entry(
        command_frame,
        textvariable=app.command_var,
        state="readonly",
        style="Command.TEntry",
    ).grid(column=0, row=0, sticky="ew")

    content_frame = ttk.Frame(app, style="Surface.TFrame")
    content_frame.grid(column=0, row=2, sticky="nsew", pady=(12, 0))
    app.rowconfigure(2, weight=1)
    content_frame.columnconfigure(0, weight=1)
    content_frame.columnconfigure(1, weight=1)
    content_frame.rowconfigure(0, weight=1)

    queue_frame = ttk.LabelFrame(content_frame, text="Job queue", style="Card.TLabelframe")
    queue_frame.grid(column=0, row=0, sticky="nsew", padx=(0, 12))
    queue_frame.columnconfigure(0, weight=1)
    queue_frame.rowconfigure(0, weight=1)

    columns = ("status", "progress", "url")
    app.queue_tree = ttk.Treeview(
        queue_frame,
        columns=columns,
        show="headings",
        height=8,
    )
    app.queue_tree.heading("status", text="Status")
    app.queue_tree.heading("progress", text="Progress")
    app.queue_tree.heading("url", text="URL")
    app.queue_tree.column("status", width=90, anchor="center")
    app.queue_tree.column("progress", width=90, anchor="center")
    app.queue_tree.column("url", width=260, anchor="w")
    app.queue_tree.configure(selectmode="browse")
    app.queue_tree.grid(column=0, row=0, sticky="nsew")
    app.queue_tree.bind(
        "<Configure>",
        lambda _evt: getattr(app, "queue_view", None)
        and app.queue_view.stretch_columns(),
    )

    queue_scroll = ttk.Scrollbar(queue_frame, orient="vertical", command=app.queue_tree.yview)
    queue_scroll.grid(column=1, row=0, sticky="ns")
    app.queue_tree.configure(yscrollcommand=queue_scroll.set)

    app.queue_tree.tag_configure(
        JobStatus.QUEUED.name,
        background=app.colors["panel"],
        foreground=app.colors["text"],
    )
    app.queue_tree.tag_configure(
        JobStatus.RUNNING.name,
        background=app.colors["accent_light"],
        foreground=app.colors["bg"],
    )
    app.queue_tree.tag_configure(
        JobStatus.COMPLETED.name,
        background=app.colors["success"],
        foreground=app.colors["bg"],
    )
    app.queue_tree.tag_configure(
        JobStatus.FAILED.name,
        background=app.colors["danger"],
        foreground=app.colors["contrast"],
    )
    app.queue_tree.tag_configure(
        JobStatus.CANCELLED.name,
        background=app.colors["warning"],
        foreground=app.colors["bg"],
    )
    app.queue_tree.tag_configure(
        JobStatus.PAUSED.name,
        background=app.colors["pause"],
        foreground=app.colors["bg"],
    )
    app.queue_tree.tag_configure(
        "EMPTY",
        background=app.colors["panel"],
        foreground=app.colors["text_alt"],
    )
    # Column widths adjust once the queue view is available.

    output_frame = ttk.LabelFrame(content_frame, text="Console output", style="Card.TLabelframe")
    output_frame.grid(column=1, row=0, sticky="nsew", padx=(12, 0))
    output_frame.columnconfigure(0, weight=1)
    output_frame.rowconfigure(0, weight=1)

    app.output_box = tk.Text(output_frame, state="disabled", height=12)
    app.output_box.grid(column=0, row=0, sticky="nsew")
    configure_text_widget(app.output_box, app)
    app.output_box.configure(font=("Consolas", 10))

    scroll = ttk.Scrollbar(output_frame, orient="vertical", command=app.output_box.yview)
    scroll.grid(column=1, row=0, sticky="ns")
    app.output_box["yscrollcommand"] = scroll.set

    button_row = ttk.Frame(app, style="Surface.TFrame")
    button_row.grid(column=0, row=3, sticky="ew", pady=(12, 0))
    button_row.columnconfigure(4, weight=1)

    app.run_button = create_button(
        app,
        button_row,
        text="Run",
        command=app._start_download,
        style="Accent.TButton",
        column=0,
        padx=(0, 8),
    )
    app.stop_button = create_button(
        app,
        button_row,
        text="Stop",
        command=app._stop_download,
        style="Danger.TButton",
        column=1,
        padx=(0, 8),
    )
    create_button(
        app,
        button_row,
        text="Clear Log",
        command=app._clear_log,
        style="Secondary.TButton",
        column=2,
        tooltip="Clear all console output lines.",
        padx=(0, 8),
    )
    create_button(
        app,
        button_row,
        text="Quit",
        command=app._on_close,
        style="Danger.TButton",
        column=3,
        tooltip="Close the gallery-dl GUI.",
    )

    status_row = ttk.Frame(app, style="Status.TFrame")
    status_row.grid(column=0, row=4, sticky="ew", pady=(6, 0))
    status_row.columnconfigure(0, weight=1)
    app.status_label = tk.Label(
        status_row,
        textvariable=app.status_var,
        anchor="w",
        bg=app.colors["surface"],
        fg=app.colors["text"],
    )
