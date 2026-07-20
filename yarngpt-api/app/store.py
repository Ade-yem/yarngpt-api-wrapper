import time
import threading
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Literal

from app.config import settings


JobStatus = Literal["queued", "processing", "completed", "failed"]


@dataclass
class Job:
    job_id: str
    status: JobStatus = "queued"
    audio: bytes | None = None
    error: str | None = None
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


class JobStore:
    """Thread-safe in-memory job store with a simple LRU eviction cap."""

    def __init__(self, max_completed: int = 200) -> None:
        self._jobs: OrderedDict[str, Job] = OrderedDict()
        self._lock = threading.Lock()
        self._max_completed = max_completed

    def create(self, job_id: str) -> Job:
        job = Job(job_id=job_id)
        with self._lock:
            self._jobs[job_id] = job
        return job

    def get(self, job_id: str) -> Job | None:
        with self._lock:
            return self._jobs.get(job_id)

    def set_processing(self, job_id: str) -> None:
        self._update(job_id, status="processing")

    def set_completed(self, job_id: str, audio: bytes) -> None:
        self._update(job_id, status="completed", audio=audio)
        self._evict_old_completed()

    def set_failed(self, job_id: str, error: str) -> None:
        self._update(job_id, status="failed", error=error)

    def pop_audio(self, job_id: str) -> bytes | None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job and job.audio is not None:
                audio = job.audio
                job.audio = None  # Free up RAM immediately after retrieval
                return audio
            return None

    def queue_depth(self) -> int:
        with self._lock:
            return sum(1 for j in self._jobs.values() if j.status == "queued")

    # ------------------------------------------------------------------
    def _update(self, job_id: str, **kwargs) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return
            for k, v in kwargs.items():
                setattr(job, k, v)
            job.updated_at = time.time()

    def _evict_old_completed(self) -> None:
        with self._lock:
            completed = [
                jid for jid, j in self._jobs.items()
                if j.status in ("completed", "failed")
            ]
            while len(completed) > self._max_completed:
                self._jobs.pop(completed.pop(0), None)


# Module-level singleton — shared between routes and worker
job_store = JobStore(max_completed=settings.max_completed_jobs)
