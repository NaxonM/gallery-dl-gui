from __future__ import annotations

from typing import Iterable, TYPE_CHECKING

from .jobs import Job, JobStatus

if TYPE_CHECKING:
    from .app import GalleryDLApp


class QueueView:
    """Utility to manage the job queue tree widget."""

    def __init__(self, app: "GalleryDLApp") -> None:
        self.app = app
        self._configure_tags()

    def refresh(self, jobs: Iterable[Job]) -> None:
        tree = self.app.queue_tree
        for item in tree.get_children():
            tree.delete(item)

        jobs = list(jobs)
        if not jobs:
            tree.insert(
                "",
                "end",
                values=("--", "--", "No jobs queued"),
                tags=("EMPTY",),
            )
            return

        for job in jobs:
            tree.insert(
                "",
                "end",
                values=(job.status.label(), job.display_progress(), job.url),
                tags=(job.status.name,),
            )

    def stretch_columns(self) -> None:
        tree = self.app.queue_tree
        total_width = max(tree.winfo_width(), 280)
        status_width = 100
        progress_width = 100
        url_width = max(total_width - status_width - progress_width - 12, 180)
        tree.column("status", width=status_width)
        tree.column("progress", width=progress_width)
        tree.column("url", width=url_width)

    def _configure_tags(self) -> None:
        colors = self.app.colors
        tree = self.app.queue_tree
        tree.tag_configure(
            JobStatus.QUEUED.name,
            background=colors["panel"],
            foreground=colors["text"],
        )
        tree.tag_configure(
            JobStatus.RUNNING.name,
            background=colors["accent_light"],
            foreground=colors["bg"],
        )
        tree.tag_configure(
            JobStatus.COMPLETED.name,
            background=colors["success"],
            foreground=colors["bg"],
        )
        tree.tag_configure(
            JobStatus.FAILED.name,
            background=colors["danger"],
            foreground=colors["contrast"],
        )
        tree.tag_configure(
            JobStatus.CANCELLED.name,
            background=colors["warning"],
            foreground=colors["bg"],
        )
        tree.tag_configure(
            JobStatus.PAUSED.name,
            background=colors["pause"],
            foreground=colors["bg"],
        )
        tree.tag_configure(
            "EMPTY",
            background=colors["panel"],
            foreground=colors["text_alt"],
        )
