"""HTTP-level tests for the read-only jobs API."""

import os
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed.feed import is_fresher

client = TestClient(app)
ROOT = Path(__file__).resolve().parents[1]


def test_jobs_returns_json_array_of_fresher_jobs():
    response = client.get("/jobs")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    jobs = response.json()
    assert isinstance(jobs, list) and jobs
    assert all(is_fresher(job) for job in jobs)
    assert all(
        {"id", "title", "company", "city", "experience", "posted_on", "url"} <= job.keys()
        for job in jobs
    )


def test_jobs_city_and_q_filters():
    response = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert response.status_code == 200
    jobs = response.json()
    assert jobs
    assert all(job["city"] == "Pune" for job in jobs)
    assert all("analyst" in job["title"].casefold() for job in jobs)


def test_jobs_city_alias_and_title_only():
    alias = client.get("/jobs", params={"city": "bangalore"}).json()
    assert alias and all(job["city"] == "Bengaluru" for job in alias)

    developers = client.get("/jobs", params={"q": "developer"}).json()
    assert developers and all("developer" in job["title"].casefold() for job in developers)


def test_jobs_defaults_to_freshers_and_can_opt_out():
    freshers = client.get("/jobs").json()
    everyone = client.get("/jobs", params={"fresher_only": "false"}).json()
    assert len(everyone) > len(freshers)


def test_jobs_unknown_city_returns_empty_200():
    response = client.get("/jobs", params={"city": "invalid-city"})
    assert response.status_code == 200
    assert response.json() == []


def test_jobs_are_newest_first():
    dates = [job["posted_on"] for job in client.get("/jobs").json()]
    assert dates == sorted(dates, reverse=True)


def test_jobs_rejects_unreasonable_query_lengths():
    assert client.get("/jobs", params={"q": "x" * 101}).status_code == 422
    assert client.get("/jobs", params={"city": "x" * 81}).status_code == 422


def test_api_loads_from_another_working_directory(tmp_path):
    code = (
        "from fastapi.testclient import TestClient\n"
        "from jobfeed.api import app\n"
        "r = TestClient(app).get('/jobs', params={'city': 'Pune'})\n"
        "assert r.status_code == 200 and isinstance(r.json(), list) and r.json()\n"
    )
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
