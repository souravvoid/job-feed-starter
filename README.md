# job-feed-starter

A small Python backend for a fictional fresher job feed. It cleans 325 job
listings in `data/jobs.json`, filters for fresher-friendly roles, removes
duplicates, and exposes the result through a read-only FastAPI endpoint.

The verbatim AI prompt used for this task is included in [`AI_PROMPT.md`](AI_PROMPT.md).

## Requirements

- Python 3.12
- [uv](https://docs.astral.sh/uv/)

## Setup and install

```bash
cd job-feed-starter
uv venv --python 3.12 .venv
source .venv/bin/activate
uv sync
```

`uv sync` installs the pinned runtime dependencies plus the `pytest`/`httpx`
development group from `pyproject.toml` and `uv.lock`. Dependencies can also be
installed directly:

```bash
uv pip install --python .venv/bin/python fastapi uvicorn pytest httpx
```

## Run the tests

```bash
uv run pytest -q
```

The supplied tests in `tests/test_feed.py` are unchanged. Additional coverage
lives in `tests/test_search.py` and `tests/test_api.py`.

## Start the API

```bash
uv run uvicorn jobfeed.api:app --host 127.0.0.1 --port 8000
```

The app resolves `data/jobs.json` relative to the project, not the caller's
working directory. The dataset is loaded on the first request and cached; set
`JOBS_PATH` to use a different JSON file. The endpoint's 200 response is
documented and validated with the `Job` Pydantic model.

### Example request

```bash
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"
```

Query parameters:

| Parameter | Meaning | Default |
| --- | --- | --- |
| `city` | Case-insensitive, alias-aware city filter (`bangalore` -> Bengaluru) | no filter |
| `q` | Case-insensitive substring match against the job title | no filter |
| `fresher_only` | Keep only roles accepting 0 or 1 years | `true` |

The response is a JSON array sorted newest first. Matching is in-memory and
read-only; unknown cities return `200 []`. `city` is limited to 80 characters
and `q` to 100; longer values return `422`.

## Limitations

- Data is loaded on the first request and cached; changes to `jobs.json`
  require a restart. Set `JOBS_PATH` to point at another dataset.
- `q` is a simple substring match on the title, with no ranking or fuzzy search.
- There is no pagination, authentication, database, or write API.
- This is a local practice project and is **not deployed**.

## Raw work and evidence

Public record of the work, commands actually run, screenshots and honest limits:

- [`docs/RAW_WORK.md`](docs/RAW_WORK.md) — raw work log (Markdown).
- [`docs/RAW_WORK.docx`](docs/RAW_WORK.docx) — the same record as a Word document with embedded screenshots.
- [`docs/screenshots/`](docs/screenshots/) — Swagger UI and `/jobs` response screenshots.
- [`docs/PUBLIC_VS_PRIVATE.md`](docs/PUBLIC_VS_PRIVATE.md) — what should be public and what must never be pushed.

No video walkthrough was uploaded; this project was not deployed.
