"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""

import json
import re
from datetime import date, datetime, timezone

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "delhi": "New Delhi",
    "new delhi": "New Delhi",
    "navi mumbai": "Mumbai",
    "mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Return a clean, canonical city name (case-insensitive aliases)."""
    if not isinstance(city, str):
        return ""
    c = " ".join(city.split())
    if not c:
        return ""
    return CITY_ALIASES.get(c.casefold(), c.title())


def _number(token):
    return float(token) if "." in token else int(token)


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not isinstance(experience, str):
        return None
    e = experience.casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = [_number(n) for n in re.findall(r"\d+(?:\.\d+)?", e)]
    return min(nums) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    if not isinstance(job, dict):
        return False
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _key_part(value):
    """Case/whitespace-insensitive value used only for duplicate detection."""
    if not isinstance(value, str):
        return ""
    return " ".join(value.split()).casefold()


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        if not isinstance(j, dict):
            continue
        k = (
            _key_part(j.get("company")),
            _key_part(j.get("title")),
            _key_part(normalize_city(j.get("city"))),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def _posted_date(value):
    """Parse an ISO date/datetime safely. Returns None for malformed values."""
    if not isinstance(value, str):
        return None
    text = value.strip()
    try:
        return date.fromisoformat(text)
    except ValueError:
        try:
            parsed = datetime.fromisoformat(text)
        except ValueError:
            return None
        if parsed.tzinfo is not None:
            parsed = parsed.astimezone(timezone.utc)
        return parsed.date()


def _sort_key(job):
    d = _posted_date(job.get("posted_on"))
    return (d is not None, d or date.min)


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city, title substring and fresher suitability.

    Results are de-duplicated, city names normalized and sorted newest first.
    Input dictionaries are never mutated.
    """
    city_key = _key_part(normalize_city(city)) if city is not None else ""
    role_key = _key_part(role_contains) if role_contains is not None else ""

    matched = []
    for job in jobs:
        if not isinstance(job, dict):
            continue
        if fresher_only and not is_fresher(job):
            continue
        job_city = normalize_city(job.get("city"))
        if city_key and _key_part(job_city) != city_key:
            continue
        if role_key and role_key not in _key_part(job.get("title")):
            continue
        matched.append(dict(job, city=job_city))

    matched = dedupe(matched)
    matched.sort(key=_sort_key, reverse=True)
    return matched


def fresher_feed(jobs):
    """Backward-compatible fresher-only view, consistent with search()."""
    return search(jobs, fresher_only=True)
