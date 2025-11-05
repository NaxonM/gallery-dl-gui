# gallery-dl GUI

Tkinter desktop front-end for the [gallery-dl](https://github.com/mikf/gallery-dl) downloader. The application lets you collect URLs, review the generated command, and launch downloads without touching the CLI while still exposing the most common switches.

## Features

- Queue any number of gallery URLs and monitor their status, progress, and exit codes.
- Preview the full `python -m gallery_dl ...` command before a job starts and watch real-time console output.
- Configure output directories, custom config files, and download archive paths directly from the main window.
- Open lightweight dialogs for advanced CLI flags, logging destinations, retry / throttling limits, and authentication credentials.
- Persist frequently used throttling and authentication preferences between sessions (passwords are never written to disk).
- Nord-inspired dark theme with tooltips on every control so new users can learn options quickly.

## Prerequisites

- Python 3.10 or later with Tkinter support (bundled on Windows and most macOS/Linux installers).
- `gallery-dl` installed and discoverable in the current Python environment:

	```pwsh
	python -m pip install --upgrade gallery-dl
	```

## Getting Started

1. Clone this repository and (optionally) create a virtual environment.
2. Install `gallery-dl` in the environment if you have not already.
3. Launch the GUI:

	 ```pwsh
	 python -m gui
	 ```

	 Windows users can alternatively double-click `setup_and_run.bat`, which will create a virtual environment (if needed), install dependencies, and start the app.

When the window opens:

- Paste or load one URL per line in the URL input box.
- Pick an output directory and (optionally) supply a custom gallery-dl config or download archive file.
- Use the **Advanced Options**, **Logging**, **Rate & Retry**, and **Authentication** dialogs to toggle less common gallery-dl switches without cluttering the main window.
- Review the command preview at the bottom, then press **Run** to enqueue the URLs. Jobs execute sequentially, and the queue and log panes update live.
- Click **Stop** to request cancellation of the active gallery-dl process.

Preferences for retry limits, sleep interval, bandwidth cap, username, cookies path, and .netrc usage are stored under `%APPDATA%\gallery-dl\gui-settings.json` (or `~/.config/gallery-dl` on non-Windows platforms). Passwords are kept in memory only.

## Development Notes

- The GUI is built with standard-library Tkinter and ttk widgets; no external GUI framework is required.
- Core modules of interest include:
	- `gui/app.py` for application wiring and controller integration.
	- `gui/controller.py` for queue management and subprocess handling.
	- `gui/options.py` for assembling gallery-dl CLI arguments.
- There are currently no automated tests. Manual testing involves launching `python -m gui`, queuing sample URLs, and observing job transitions, log output, and preference persistence.

Pull requests that add tests, improve error handling, or expand platform support are welcome.

