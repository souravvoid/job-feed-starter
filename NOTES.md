# Notes

- Broken: `min_years` took the last number ("0-2 yrs" -> 2); city aliases were case-sensitive; `dedupe` compared raw, case-sensitive company/title/city.
- Changed: fixed range parsing, alias-aware city normalization, whitespace/case-insensitive dedupe, and added the required `search()` with newest-first sorting and safe date handling.
- Added: read-only FastAPI `GET /jobs` (city, q, fresher_only), stable data path, query length limits, generic 500 handler, no CORS.
- Tests: supplied 3/3 pass unchanged; full suite 49 passed (3 supplied + 46 added), including API and alternate-working-directory checks.
- Discarded: frontend track, database/persistence, auth, pagination, Docker, and deployment; none were needed for the backend task.
- Limitations: data is loaded once into memory; title search is a case-insensitive substring match (no fuzzy/ranking); no production deployment was performed.
