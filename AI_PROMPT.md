# AI prompt used for this submission

This is the verbatim prompt provided to the AI coding assistant for this task.
It is included because the submission requires the AI prompt to be attached.

```text
Act as a senior Python backend engineer, application security reviewer, and strict test-driven engineering mentor.

PROJECT:
Beep Hiring Task – Engineering Backend Track
Repository: job-feed-starter
Input: 325 fictional job listings in data/jobs.json.

PRIMARY OBJECTIVE:
Fix all existing bugs, implement the required search functionality, expose a working HTTP API, test it thoroughly, document changes, and prepare a clean public GitHub repository.

NON-NEGOTIABLE CONSTRAINTS:
1. Use Python and uv exclusively for Python environment/dependency management.
2. Use an isolated .venv. Never install packages globally.
3. Hard storage budget: 100 MB TOTAL for project + virtual environment + dependency/cache footprint. Target below 80 MB to maintain a safety margin.
4. No Docker, Node.js, frontend, database, heavy ML libraries, unnecessary packages, or generated build artifacts.
5. Use FastAPI and Uvicorn for the backend. pytest and HTTPX for testing.
6. Do not execute unknown scripts or install dependencies from untrusted sources.
7. Do not run project commands with sudo/root.
8. Do not modify or weaken the supplied tests.
9. Preserve required function names and signatures.
10. Timebox the work to 90 minutes. Prioritize correctness over unnecessary polish.
11. Do not fabricate deployment, testing, or GitHub publication success.

PHASE 1 — REPOSITORY AND SECURITY INSPECTION

Before changing anything:
- Inspect the complete directory structure.
- Read README.md and ISSUE.md.
- Inspect jobfeed/feed.py, tests/test_feed.py and data/jobs.json.
- Verify that the archive has no path traversal entries or suspicious executable files.
- Inspect Python code for subprocess execution, eval, exec, pickle, unexpected network access, credential access, filesystem modification, and obfuscated code.
- Never execute unknown files during inspection.
- Confirm the dataset contains 325 records and inspect its schema.
- Preserve the original dataset and supplied tests.
- Record the original Git status and do not overwrite existing user changes.

PHASE 2 — CREATE THE UV ENVIRONMENT

Use the existing project directory.

Create:
uv venv --python 3.12 .venv

Activate:
source .venv/bin/activate

Set:
export UV_CACHE_DIR=/tmp/uv-beep-cache

Install only the necessary dependencies, without retaining package caches:
uv pip install --python .venv/bin/python --no-cache fastapi uvicorn pytest httpx

Do not use pip globally.

If Python 3.12 is unavailable, inspect available Python versions and use a compatible installed version. Do not download large runtimes without approval.

Create or update a minimal pyproject.toml with appropriate project metadata and dependency declarations. Keep dependency versions reproducible. Avoid unnecessary development dependencies.

PHASE 3 — FIX EXISTING BUGS

Read ISSUE.md and fix the implementation without editing tests.

A. normalize_city(city)
- Strip leading/trailing whitespace.
- Handle case-insensitive city aliases.
- bangalore and Bangalore -> Bengaluru.
- gurgaon -> Gurugram.
- delhi -> New Delhi.
- navi mumbai -> Mumbai.
- PUNE -> Pune.
- Preserve reasonable title casing for unknown cities.
- Handle empty or invalid input safely without silently inventing cities.

B. min_years(experience)
- Return the LOWEST numerical value in experience ranges.
- 0-2 yrs -> 0.
- 1-3 years -> 1.
- 5+ years -> 5.
- Fresher / internship -> 0.
- Return None when no valid numerical value exists.
- Avoid incorrectly selecting the last number in a range.

C. is_fresher(job)
- A job is suitable if its minimum experience is 0 or 1.
- Reject jobs requiring more than one year.
- Handle malformed experience values safely.

D. dedupe(jobs)
- Normalize company, title and city when constructing duplicate keys.
- Use whitespace stripping and casefold() for comparisons.
- Make duplicate detection case-insensitive.
- Tracking query parameters must not cause the same job to be treated as a different listing.
- Preserve the first occurrence and original record contents.
- Do not mutate input dictionaries.
- Follow the documented same-company + same-title + same-city deduplication semantics.

PHASE 4 — IMPLEMENT THE BACKEND SEARCH FUNCTION

Required exact signature:

search(jobs, city=None, role_contains=None, fresher_only=True)

Implement in jobfeed/feed.py.

Requirements:
- Preserve this exact public function name and parameter names.
- Accept an iterable/list of job dictionaries.
- Apply fresher filtering by default.
- Allow fresher_only=False to return experienced jobs too.
- Apply optional city filtering.
- City comparisons must be case-insensitive and alias-aware.
- Apply optional role_contains matching against the job title.
- Role search must be case-insensitive and whitespace-tolerant.
- Support combinations of city and role filters.
- Normalize output city names.
- Remove duplicates.
- Sort newest first using posted_on.
- Parse ISO dates safely.
- Invalid or missing dates should sort after valid dates.
- Do not mutate original job objects.
- Preserve existing functions and backward compatibility.

Expected usage:

search(jobs, city="Pune", role_contains="analyst")
search(jobs, fresher_only=True)
search(jobs, fresher_only=False)
search(jobs, city="Bangalore", role_contains="developer")

Use efficient, readable Python. Avoid overengineering.

PHASE 5 — BUILD THE HTTP API

Implement a small FastAPI application.

Recommended module:
jobfeed/api.py

Required endpoint:

GET /jobs?city=Pune&q=analyst

Requirements:
- Load data/jobs.json from a stable project-relative path.
- Do not depend on the caller's current working directory.
- Map q to role_contains.
- Map city to city.
- Default fresher_only to true.
- Optionally expose fresher_only as a boolean query parameter.
- Return a JSON array of matching jobs sorted newest first.
- Return HTTP 200 with an empty array when there are no matches.
- Validate query lengths and reject unreasonable inputs.
- Use appropriate HTTP error handling.
- Do not expose local filesystem paths, stack traces or environment variables.
- No arbitrary file paths supplied by API users.
- No shell execution or dynamic code execution.
- No authentication requirement for this fictional public read-only dataset.
- Do not add permissive wildcard CORS unnecessarily.
- Do not expose debug mode in deployment.
- Keep the implementation small and maintainable.

Start command:

uv run uvicorn jobfeed.api:app --host 127.0.0.1 --port 8000

Test:
GET http://127.0.0.1:8000/jobs?city=Pune&q=analyst

Also test:
GET http://127.0.0.1:8000/jobs
GET http://127.0.0.1:8000/jobs?city=bangalore
GET http://127.0.0.1:8000/jobs?q=developer
GET http://127.0.0.1:8000/jobs?city=invalid-city

PHASE 6 — TESTING

First run the supplied tests without modification:

uv run pytest -q

Then add separate tests for:
- fresher range parsing.
- case-insensitive city aliases.
- duplicate normalization.
- tracking parameter handling.
- city-only filtering.
- title-only filtering.
- combined filtering.
- fresher_only=False.
- newest-first sorting.
- malformed dates.
- empty results.
- API query parameters.
- HTTP response status and JSON structure.
- API loading when launched from another working directory.

Use HTTPX with FastAPI's test client or an appropriate ASGI transport.

Do not delete tests or change expected assertions to make tests pass.

Run all tests again after implementation.

PHASE 7 — SECURITY AND QUALITY AUDIT

Check:
- No hardcoded secrets or credentials.
- No dangerous shell commands.
- No arbitrary file access through request parameters.
- No user-controlled SQL or shell execution.
- No unsafe deserialization.
- No unnecessary network calls.
- No dependency installation scripts.
- No debug information or sensitive environment values in responses.
- No accidental mutation of supplied data.
- No overly broad CORS policy.

Create a .gitignore containing at minimum:
.venv/
__pycache__/
.pytest_cache/
.uv_cache/
.env
*.py[cod]
.DS_Store

Never commit environment files, access tokens, private keys or local caches.

PHASE 8 — STORAGE BUDGET ENFORCEMENT

The maximum allowed footprint is 100 MB.

Measure:
- Repository size.
- .venv size.
- Temporary dependency cache size.
- Generated artifacts.

Use du -sh and du -sb.

Target:
- Prefer total below 80 MB.
- Absolute maximum 100 MB.
- Keep UV cache outside the repository.
- Delete temporary cache after successful installation/testing.
- Never delete supplied source files or data to reduce size.
- Do not generate unnecessary lockfiles, reports, binaries or build outputs.
- If the budget is exceeded, STOP and report the cause. Do not silently remove required files.

PHASE 9 — DOCUMENTATION

Create NOTES.md with no more than 10 lines.

Include:
- What was broken.
- What changed.
- What was discarded or intentionally not implemented.
- Test results.
- Any limitations.

Update README.md with:
- Project overview.
- Python/uv setup.
- Installation commands.
- How to run tests.
- How to start the API.
- Example API request.
- Honest limitations.

Keep documentation factual.

PHASE 10 — GITHUB PREPARATION

Prepare the repository for a public GitHub submission.

- Inspect git status.
- Check for secrets.
- Check that tests and required files are included.
- Use a meaningful commit message.
- Do not overwrite an existing remote or branch.
- Do not force-push.
- Do not expose credentials in Git history.
- If GitHub authentication is already configured, ask before creating a public repository or pushing.
- Never request that I paste personal access tokens into chat.
- If authentication is unavailable, give me exact commands to create and push the repository manually.

PHASE 11 — FINAL REPORT

At the end, provide:

1. Files modified and created.
2. Original bugs and fixes.
3. Exact required search() signature.
4. API endpoint and example request.
5. Original supplied test results.
6. New test results.
7. Security findings and limitations.
8. Actual measured disk footprint in MB.
9. GitHub status and repository URL, if genuinely published.
10. Deployment status and live URL, if genuinely deployed.

Do not claim deployment or GitHub publication if it did not happen.

IMPORTANT:
The task explicitly permits AI assistance. Preserve honest engineering decisions and explain them clearly because the candidate must be able to explain and modify the code during a live technical interview.

Start by inspecting the repository. Do not make changes until you understand ISSUE.md and the supplied tests. Then proceed phase by phase.
```
