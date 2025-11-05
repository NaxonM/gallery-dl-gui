from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import List, Optional

from .options import DownloadOptions


class JobStatus(Enum):
    QUEUED = auto()
    RUNNING = auto()
    PAUSED = auto()
    COMPLETED = auto()
    FAILED = auto()
    CANCELLED = auto()

    def label(self) -> str:
        return self.name.title()


@dataclass(slots=True)
class Job:
    job_id: int
    url: str
    options: DownloadOptions
    status: JobStatus = JobStatus.QUEUED
    progress: int = 0
    total: Optional[int] = None
    exit_code: Optional[int] = None
    errors: List[str] = field(default_factory=list)
    command: List[str] = field(default_factory=list)

    def display_progress(self) -> str:
        if self.status in {JobStatus.COMPLETED}:
            return "100%"
        if self.status in {JobStatus.CANCELLED, JobStatus.FAILED}:
            return "--"
        if self.total:
            return f"{self.progress}/{self.total}"
        if self.progress:
            return f"{self.progress}%"
        return "0%"
