# Public view: what should be shared and what must stay private

This repo is public: **https://github.com/souravvoid/job-feed-starter**.
Anyone with the link can open it. Use this checklist before every push.

## Should be public (safe to push)

| Item | Where | Why |
|---|---|---|
| Source code | `jobfeed/feed.py`, `jobfeed/api.py`, `jobfeed/__init__.py` | The actual deliverable. |
| Dataset | `data/jobs.json` | Supplied fictional 325 listings; no personal data. |
| Tests | `tests/test_feed.py`, `tests/test_search.py`, `tests/test_api.py` | Proves the work; supplied test is unchanged. |
| Brief and setup docs | `README.md`, `ISSUE.md`, `AI_PROMPT.md` | Shows the task and how to run the project. |
| Required notes | `NOTES.md` | 8 lines: what broke, changed, discarded, not deployed. |
| Raw work evidence | `docs/RAW_WORK.md`, `docs/RAW_WORK.docx` | Commands actually run and honest limits. |
| Screenshots | `docs/screenshots/` | Swagger UI and `/jobs` response only; no personal data. |
| Dependency lock | `pyproject.toml`, `uv.lock` | Reproducible setup with pinned versions. |
| Ignore rules | `.gitignore` | Shows private files are excluded. |

## Must stay private (never push)

| Item | Example | Why / what to do |
|---|---|---|
| Virtual environment | `.venv/` | Large, machine-specific, rebuildable with `uv sync`. Already ignored. |
| Secrets and credentials | `.env`, `.env.*`, API keys, tokens, passwords | Would be exposed permanently in git history. Keep local only. |
| Python caches | `__pycache__/`, `.pyc`, `.pytest_cache/` | Generated noise, not source. Already ignored. |
| Tool/agent config | `.claude/`, editor/OS junk | Local settings; not part of the submission. Already ignored. |
| Local absolute paths or machine names | e.g. `/home/sourav/...` in docs | Not useful to reviewers; use relative paths. |
| Personal data | Real names, emails, IDs, private screenshots | Not present here; never add. |
| Generated video | local MP4 walkthrough | Not uploaded for this submission; honesty is stated in the docs. |

## Verify before pushing

```bash
# 1. See exactly what will be committed
git status --short
git diff --cached --stat

# 2. Scan staged content for secrets
git grep -nEi '(api[_-]?key|secret|token|password|BEGIN (RSA|OPENSSH) PRIVATE KEY)' --cached -- . || true

# 3. Confirm private paths are ignored
git check-ignore -v .venv .env __pycache__ .pytest_cache || true

# 4. Push only when the list above is clean
git push origin main
```

Current state: only the public items from the first table are tracked. `.gitignore`
excludes `.venv/`, caches, `.env*`, bytecode and local tool config. The working tree
is clean after the evidence push (`5af15e1`).
