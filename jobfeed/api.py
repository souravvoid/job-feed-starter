"""Read-only HTTP API for the fictional fresher job feed."""

import json
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse

from jobfeed.feed import search

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "jobs.json"

with DATA_PATH.open(encoding="utf-8") as f:
    JOBS = json.load(f)

app = FastAPI(title="Job Feed API", version="1.0.0")


@app.get("/jobs")
def list_jobs(
    city: str | None = Query(default=None, max_length=80),
    q: str | None = Query(default=None, max_length=100),
    fresher_only: bool = Query(default=True),
):
    """Return matching jobs, newest first. `q` matches the job title."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)


@app.exception_handler(Exception)
async def unhandled_exception(_request, _exc):
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
