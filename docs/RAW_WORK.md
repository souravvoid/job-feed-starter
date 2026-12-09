# Raw work, evidence and experiments

This file is the unpolished record for the Beep Hiring Task (Engineering Backend Track).
The repo itself is the deliverable; this document records what was observed, tested and
deliberately not done. Screenshots are in `docs/screenshots/`.

## 1. Original brief (as read from README.md and ISSUE.md)

- Fix the broken fresher feed over 325 fictional listings in `data/jobs.json`.
- Add `search(jobs, city=None, role_contains=None, fresher_only=True)`.
- Expose `GET /jobs?city=Pune&q=analyst`.
- Keep the three supplied tests in `tests/test_feed.py` unchanged.
- Write `NOTES.md` (max 10 lines): what broke, what changed, what was discarded, deployment status.
- Submit as a public GitHub repo.

## 2. What broke

| Bug | Observation | Supplied test |
|---|---|---|
| `min_years()` took the last number in a range | `"0-2 yrs"` produced `2`, so freshers were excluded | `test_min_years_takes_the_lowest_number` |
| City matching was case/alias sensitive | `"bangalore"` and `"PUNE"` did not match canonical names | `test_city_aliases_ignore_case` |
| `dedupe()` compared raw fields and URL | Case/whitespace variants and `utm_source` tracking params survived as duplicates | `test_dedupe_ignores_case_and_tracking_params` |

## 3. What changed

- `jobfeed/feed.py`
  - `normalize_city()`: whitespace collapse, `casefold()` alias lookup, `title()` fallback, `""` for invalid input.
  - `min_years()`: regex `r"\d+(?:\.\d+)?"`, `min(nums)`; `"fresher"`/`"intern"` -> 0; no number -> `None`.
  - `is_fresher()`: `years is not None and years <= 1`.
  - `dedupe()`: normalized `(company, title, city)` key, first occurrence kept, input not mutated, URL ignored.
  - `_posted_date()`: strict ISO `date`/`datetime`, trailing garbage rejected, timezone-aware values converted to UTC.
  - `search()`: exact required signature; city/title filters, fresher filter, dedupe, newest-first sort, invalid dates last, copies rows.
- `jobfeed/api.py`
  - `create_app()` factory + module-level `app`.
  - `get_jobs()` dependency, `JOBS_PATH` override, data path resolved relative to project, cache keyed by resolved path.
  - `GET /jobs` with `city`, `q`, `fresher_only`; response model `Job`; query length limits; generic 500 handler that logs but does not leak internals.
- Tests: `tests/test_search.py` and `tests/test_api.py` added. `tests/test_feed.py` and `data/jobs.json` were not changed.
- Docs: `README.md`, `NOTES.md` (8 lines), `AI_PROMPT.md` (verbatim task prompt).

## 4. Test execution (actually run)

Command:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider
```

Result:

```text
................................................................        [100%]
=============================== warnings summary ===============================
.venv/lib/python3.12/site-packages/fastapi/testclient.py:1
  /home/sourav/Goat/Backend engineering/job/job-feed-starter/.venv/lib/python3.12/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
56 passed, 1 warning in 0.68s
```

The warning is a dependency deprecation notice, not a test failure. No test was edited to make a failure pass.

## 5. Local run experiment

Started with the existing virtual environment (no install):

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m uvicorn jobfeed.api:app --host 127.0.0.1 --port 8000
```

Probe:

```bash
curl -sS -o /tmp/opencode/jobs_response.json -w 'HTTP %{http_code} | %{size_download} bytes | %{time_total}s\n' 'http://127.0.0.1:8000/jobs?city=Pune&q=analyst'
```

Output:

```text
HTTP 200 | 159 bytes | 0.016840s
rows: 1
first: {'id': 'J156', 'title': 'Data Analyst', 'company': 'Acme Labs', 'city': 'Pune', 'experience': '0-2 yrs', 'posted_on': '2026-11-13', 'url': 'https://jobs.example.com/156'}
keys: ['city', 'company', 'experience', 'id', 'posted_on', 'title', 'url']
```

Screenshots:
- `docs/screenshots/swagger_ui.png` — FastAPI Swagger UI at `/docs`, showing the three query parameters and their limits.
- `docs/screenshots/jobs_response.png` — raw JSON for `/jobs?city=Pune&q=analyst`.

## 6. Environment / footprint (measured)

| Item | Value |
|---|---|
| Python | 3.12.15 (`.venv/bin/python`) |
| uv | 0.13.1 |
| Total project + `.venv` | 29 MB |
| `.venv` | 28 MB |
| data / jobfeed / tests | 68 KB / 40 KB / 172 KB |
| Runtime deps | `fastapi==0.165.2`, `uvicorn==0.56.0` |
| Dev deps | `pytest==9.2.0`, `httpx==0.29.0` |

Maximum allowed footprint was 100 MB. No dependencies were installed globally.

## 7. Honest limits — what was NOT done

- **No video was uploaded.** A local narrated walkthrough was generated for practice, then deleted at request. There is no public video link for this submission. If shortlisted, the work will be walked through live.
- **No live deployment / public URL.** The app was only run on `127.0.0.1:8000`. `NOTES.md` says so.
- **No frontend** (the brief allowed the backend track).
- **No database, auth, rate limiting, pagination or CORS.** The dataset is fictional and read-only, so those were judged out of scope — they were not implemented.
- **No real-data or load testing.** Only the supplied 325-record fictional dataset and local test suite were exercised.
- **Known minor warning:** Starlette deprecates `httpx` in `TestClient`; left as-is to avoid dependency changes.
- **Design limitation:** `q` is a case-insensitive substring match on title, not fuzzy/ranked search. Dataset is cached after first load; restart or set `JOBS_PATH` to pick up file changes.

## 8. Git state before this evidence push

```text
branch: main
tracking: origin/main
remote origin: git@github.com:souravvoid/job-feed-starter.git
HEAD before push: 0200360 Add verbatim AI prompt used for submission
working tree: clean
```
