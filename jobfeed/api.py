"""Read-only HTTP API for the fictional fresher job feed."""

import json
import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict

from jobfeed.feed import search

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "jobs.json"
DEFAULT_DATA_PATH = DATA_PATH

REQUIRED_JOB_FIELDS = ("id", "title", "company", "city", "experience")
OPTIONAL_JOB_FIELDS = ("posted_on", "url")


class Job(BaseModel):
    """Public representation of a job listing."""

    model_config = ConfigDict(extra="ignore")

    id: str
    title: str
    company: str
    city: str
    experience: str
    posted_on: str | None = None
    url: str | None = None


def _is_usable_job(job: object) -> bool:
    """Keep records that satisfy the public contract; ignore malformed rows."""
    if not isinstance(job, dict):
        return False
    if not all(isinstance(job.get(field), str) for field in REQUIRED_JOB_FIELDS):
        return False
    return all(
        job.get(field) is None or isinstance(job.get(field), str)
        for field in OPTIONAL_JOB_FIELDS
    )


@lru_cache(maxsize=1)
def _load_jobs(path: str) -> list[dict]:
    with Path(path).open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("jobs data must be a JSON array")
    jobs = [job for job in data if _is_usable_job(job)]
    if len(jobs) != len(data):
        logger.warning("Ignoring %d malformed job record(s)", len(data) - len(jobs))
    return jobs


def get_jobs() -> list[dict]:
    """Resolve the operator-configured dataset and return cached records."""
    configured = os.environ.get("JOBS_PATH") or DATA_PATH
    return _load_jobs(str(Path(configured)))


def create_app() -> FastAPI:
    app = FastAPI(
        title="Job Feed API",
        version="1.0.0",
        description="Read-only search over a fictional fresher job dataset.",
    )

    @app.get(
        "/jobs",
        response_model=list[Job],
        tags=["jobs"],
        summary="List matching jobs",
        description="Return jobs matching the optional city and title filters, newest first.",
    )
    def list_jobs(
        city: Annotated[
            str | None,
            Query(
                max_length=80,
                description="City name; case-insensitive and alias-aware.",
                examples=["Pune"],
            ),
        ] = None,
        q: Annotated[
            str | None,
            Query(
                max_length=100,
                description="Case-insensitive substring matched against the job title.",
                examples=["analyst"],
            ),
        ] = None,
        fresher_only: Annotated[
            bool,
            Query(
                description="Keep only roles accepting 0 or 1 years of experience.",
            ),
        ] = True,
        jobs: list[dict] = Depends(get_jobs),
    ) -> list[dict]:
        return search(jobs, city=city, role_contains=q, fresher_only=fresher_only)

    @app.exception_handler(Exception)
    async def unhandled_exception(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error on %s", request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    return app


app = create_app()
