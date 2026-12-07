# Notes

- Broken: `min_years` took the last number ("0-2 yrs" -> 2); city aliases were case-sensitive; `dedupe` compared raw, case-sensitive company/title/city.
- Changed: fixed range parsing, alias-aware city normalization, whitespace/case-insensitive dedupe, strict ISO date/datetime handling, and added `search()` with newest-first sorting.
- Added: read-only FastAPI `GET /jobs` with a `Job` response model, app factory, cached `get_jobs` dependency, query metadata/limits, a logged generic 500 handler, and no CORS.
- Tests: supplied 3/3 pass unchanged; full suite 56 passed (3 supplied + 53 added), including API, DI, OpenAPI, 500-handler, and alternate-CWD checks.
- Discarded: frontend track, database/persistence, auth, pagination, Docker, and deployment; none were needed for the backend task.
- Limitations: data is cached after the first request (set `JOBS_PATH` to override); title search is a substring match (no ranking); no production deployment was performed.
