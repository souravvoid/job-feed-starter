"""HTTP-level tests for the read-only jobs API."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from jobfeed.api import app, create_app, get_jobs
from jobfeed.feed import is_fresher

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_jobs_returns_json_array_of_fresher_jobs(client):
    response = client.get("/jobs")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    jobs = response.json()
    assert isinstance(jobs, list) and jobs
    assert all(is_fresher(job) for job in jobs)
    assert all(
        set(job) == {"id", "title", "company", "city", "experience", "posted_on", "url"}
        for job in jobs
    )


def test_jobs_city_and_q_filters(client):
    response = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert response.status_code == 200
    jobs = response.json()
    assert jobs
    assert all(job["city"] == "Pune" for job in jobs)
    assert all("analyst" in job["title"].casefold() for job in jobs)


def test_jobs_city_alias_and_title_only(client):
    alias = client.get("/jobs", params={"city": "bangalore"}).json()
    assert alias and all(job["city"] == "Bengaluru" for job in alias)

    developers = client.get("/jobs", params={"q": "developer"}).json()
    assert developers and all("developer" in job["title"].casefold() for job in developers)


def test_jobs_defaults_to_freshers_and_can_opt_out(client):
    freshers = client.get("/jobs").json()
    everyone = client.get("/jobs", params={"fresher_only": "false"}).json()
    assert len(everyone) > len(freshers)


def test_jobs_unknown_city_returns_empty_200(client):
    response = client.get("/jobs", params={"city": "invalid-city"})
    assert response.status_code == 200
    assert response.json() == []


def test_jobs_are_newest_first(client):
    dates = [job["posted_on"] for job in client.get("/jobs").json()]
    assert dates == sorted(dates, reverse=True)


def test_jobs_rejects_unreasonable_query_lengths(client):
    assert client.get("/jobs", params={"q": "x" * 101}).status_code == 422
    assert client.get("/jobs", params={"city": "x" * 81}).status_code == 422


def test_openapi_documents_response_model():
    schema = app.openapi()
    operation = schema["paths"]["/jobs"]["get"]
    ref = operation["responses"]["200"]["content"]["application/json"]["schema"]["items"]["$ref"]
    assert ref == "#/components/schemas/Job"
    assert set(schema["components"]["schemas"]["Job"]["properties"]) == {
        "id", "title", "company", "city", "experience", "posted_on", "url"
    }


def test_jobs_dependency_can_be_overridden():
    synthetic = [{
        "id": "T1", "title": "Data Analyst", "company": "Test Co",
        "city": "bangalore", "experience": "Fresher",
        "posted_on": None, "url": "https://example.test/1",
        "internal_note": "not public",
    }]
    test_app = create_app()
    test_app.dependency_overrides[get_jobs] = lambda: synthetic
    with TestClient(test_app) as c:
        response = c.get("/jobs", params={"city": "Bangalore"})
    assert response.status_code == 200
    expected = {k: v for k, v in synthetic[0].items() if k != "internal_note"}
    expected["city"] = "Bengaluru"
    assert response.json() == [expected]


def test_jobs_path_environment_override_skips_malformed_records(tmp_path, monkeypatch):
    synthetic = [{
        "id": "E1", "title": "Backend Developer", "company": "Env Co",
        "city": "pune", "experience": "Fresher",
        "posted_on": "2026-02-01", "url": "https://example.test/e1",
    }]
    path = tmp_path / "jobs.json"
    path.write_text(json.dumps([synthetic[0], {"id": "bad"}]), encoding="utf-8")
    monkeypatch.setenv("JOBS_PATH", str(path))
    with TestClient(create_app()) as c:
        response = c.get("/jobs", params={"city": "Pune"})
    assert response.status_code == 200
    assert response.json() == [dict(synthetic[0], city="Pune")]


def test_unhandled_exception_returns_generic_500():
    test_app = create_app()

    @test_app.get("/boom")
    def boom():
        raise RuntimeError("sensitive detail /tmp/secret")

    with TestClient(test_app, raise_server_exceptions=False) as c:
        response = c.get("/boom")
    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    assert "sensitive" not in response.text


def test_api_loads_from_another_working_directory(tmp_path):
    code = (
        "from fastapi.testclient import TestClient\n"
        "from jobfeed.api import app\n"
        "r = TestClient(app).get('/jobs', params={'city': 'Pune'})\n"
        "assert r.status_code == 200 and isinstance(r.json(), list) and r.json()\n"
    )
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        filter(None, [str(ROOT), env.get("PYTHONPATH")])
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
