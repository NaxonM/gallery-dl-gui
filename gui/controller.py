from __future__ import annotations

import copy
import queue
import subprocess
import sys
import threading
from collections import deque
from dataclasses import dataclass
from typing import Any, Deque, Iterable, List, Optional

from .jobs import Job, JobStatus
from .options import DownloadOptions

GALLERY_DL_MODULE = "gallery_dl"


@dataclass(slots=True)
class ControllerEvent:
    event: str
    job_id: Optional[int] = None
    text: Optional[str] = None
    data: Optional[dict[str, Any]] = None


class GalleryDLController:
    """Manage gallery-dl subprocess execution with job queue support."""

    def __init__(self) -> None:
        self.process: subprocess.Popen[str] | None = None
        self.output_queue: "queue.Queue[ControllerEvent]" = queue.Queue()
        self._jobs: List[Job] = []
        self._job_queue: Deque[Job] = deque()
        self._job_counter = 1
        self._lock = threading.Lock()
        self.current_job: Optional[Job] = None

    def is_running(self) -> bool:
        return self.process is not None and self.process.poll() is None

    def has_pending_jobs(self) -> bool:
        if self.is_running():
            return True
        with self._lock:
            return any(job.status == JobStatus.QUEUED for job in self._job_queue)

    def enqueue(self, urls: Iterable[str], options: DownloadOptions) -> List[Job]:
        url_list = [url for url in urls if url]
        if not url_list:
            raise ValueError("At least one URL must be provided")

        created: List[Job] = []
        with self._lock:
            for url in url_list:
                job_options = options.clone()
                job = Job(job_id=self._job_counter, url=url, options=job_options)
                self._job_counter += 1
                self._jobs.append(job)
                self._job_queue.append(job)
                created.append(job)
            should_start = not self.is_running()

        if should_start:
            self._start_next_job()

        self.output_queue.put(
            ControllerEvent(
                event="jobs-queued",
                job_id=None,
                text=f"Queued {len(created)} job(s).",
                data={
                    "job_ids": [job.job_id for job in created],
                    "urls": [job.url for job in created],
                },
            )
        )
        return created

    def get_jobs(self) -> List[Job]:
        with self._lock:
            return copy.deepcopy(self._jobs)

    def get_current_job(self) -> Optional[Job]:
        with self._lock:
            if self.current_job is None:
                return None
            return copy.deepcopy(self.current_job)

    def peek_next_job(self) -> Optional[Job]:
        with self._lock:
            for job in self._job_queue:
                if job.status == JobStatus.QUEUED:
                    return copy.deepcopy(job)
        return None

    def _start_next_job(self) -> None:
        if self.is_running():
            return

        next_job: Optional[Job] = None
        with self._lock:
            while self._job_queue:
                candidate = self._job_queue.popleft()
                if candidate.status not in {
                    JobStatus.CANCELLED,
                    JobStatus.COMPLETED,
                    JobStatus.FAILED,
                }:
                    next_job = candidate
                    break

        if next_job is None:
            self.output_queue.put(ControllerEvent(event="queue-empty"))
            return

        self._launch_job(next_job)

    def _launch_job(self, job: Job) -> None:
        command = [sys.executable, "-m", GALLERY_DL_MODULE]
        command.extend(job.options.to_args())
        command.append(job.url)
        job.command = command
        job.status = JobStatus.RUNNING
        job.progress = 0
        job.total = None

        with self._lock:
            self.current_job = job

        self.output_queue.put(
            ControllerEvent(
                event="job-started",
                job_id=job.job_id,
                text=" ".join(command),
            )
        )

        try:
            self.process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        except FileNotFoundError as exc:
            job.status = JobStatus.FAILED
            job.errors.append(str(exc))
            self.process = None
            self.output_queue.put(
                ControllerEvent(
                    event="job-error",
                    job_id=job.job_id,
                    text=f"Failed to start gallery-dl: {exc}",
                )
            )
            self._start_next_job()
            return

        worker = threading.Thread(target=self._drain_output, args=(job,), daemon=True)
        worker.start()

    def _drain_output(self, job: Job) -> None:
        assert self.process is not None
        process = self.process
        for line in process.stdout or []:
            self.output_queue.put(
                ControllerEvent(event="line", job_id=job.job_id, text=line)
            )

        exit_code = process.wait()

        with self._lock:
            if self.current_job is job:
                self.current_job = None
            self.process = None

        if job.status == JobStatus.CANCELLED:
            job.exit_code = None
            self.output_queue.put(
                ControllerEvent(event="job-cancelled", job_id=job.job_id)
            )
        else:
            job.exit_code = exit_code
            if exit_code == 0:
                job.status = JobStatus.COMPLETED
            else:
                job.status = JobStatus.FAILED
                job.errors.append(f"Exit code {exit_code}")
            self.output_queue.put(
                ControllerEvent(
                    event="job-finished",
                    job_id=job.job_id,
                    data={"exit_code": exit_code},
                )
            )

        self._start_next_job()

    def stop(self) -> None:
        if not self.is_running():
            return

        with self._lock:
            job = self.current_job
            if job is not None:
                job.status = JobStatus.CANCELLED

        assert self.process is not None
        self.process.terminate()
        self.output_queue.put(
            ControllerEvent(
                event="job-cancel-requested",
                job_id=job.job_id if job else None,
                text="Termination requested by user.",
            )
        )

    def consume_available_output(self) -> List[ControllerEvent]:
        events: List[ControllerEvent] = []
        while True:
            try:
                event = self.output_queue.get_nowait()
            except queue.Empty:
                break
            events.append(event)
        return events
