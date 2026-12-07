"""Additional tests for the feed helpers and search()."""

import copy

import pytest

from jobfeed.feed import dedupe, fresher_feed, is_fresher, min_years, normalize_city, search


@pytest.mark.parametrize(
    ("experience", "expected"),
    [
        ("0-2 yrs", 0),
        ("1-3 years", 1),
        ("5+ years", 5),
        ("10-15 years", 10),
        ("0 to 1 year", 0),
        ("2+ years", 2),
        ("Fresher", 0),
        ("Freshers welcome", 0),
        ("Internship", 0),
        ("1.5 years", 1.5),
        ("", None),
        ("no numbers here", None),
        (None, None),
    ],
)
def test_min_years_uses_lowest_number(experience, expected):
    assert min_years(experience) == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("bangalore", "Bengaluru"),
        ("  Bangalore  ", "Bengaluru"),
        ("PUNE", "Pune"),
        ("gurgaon", "Gurugram"),
        ("delhi", "New Delhi"),
        ("navi mumbai", "Mumbai"),
        ("kochi", "Kochi"),
        ("", ""),
        ("   ", ""),
        (None, ""),
    ],
)
def test_normalize_city_aliases_and_titles(raw, expected):
    assert normalize_city(raw) == expected


def test_is_fresher_accepts_zero_and_one_year_only():
    assert is_fresher({"experience": "0-2 yrs"}) is True
    assert is_fresher({"experience": "1-3 years"}) is True
    assert is_fresher({"experience": "2+ years"}) is False
    assert is_fresher({"experience": "unknown"}) is False
    assert is_fresher({}) is False


def test_dedupe_ignores_case_whitespace_and_city_aliases():
    a = {"company": " Acme  Labs ", "title": "Data Analyst", "city": "bangalore"}
    b = {"company": "acme labs", "title": " DATA  ANALYST ", "city": "Bengaluru"}
    assert dedupe([a, b]) == [a]


def test_dedupe_tracking_parameters_do_not_create_new_listing():
    a = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune", "url": "https://x/1"}
    b = {
        "company": "Acme Labs",
        "title": "DATA ANALYST",
        "city": "pune",
        "url": "https://x/1?utm_source=feed&utm_campaign=jobs",
    }
    assert dedupe([a, b]) == [a]


def test_dedupe_preserves_first_record_and_does_not_mutate_inputs():
    a = {"company": "Acme", "title": "Dev", "city": "Pune", "url": "u1"}
    b = {"company": "acme", "title": "dev", "city": "PUNE", "url": "u2"}
    before = copy.deepcopy([a, b])
    result = dedupe([a, b])
    assert result == [a]
    assert result[0] is a
    assert [a, b] == before


JOBS = [
    {"id": "1", "title": "Data Analyst", "company": "Acme", "city": "Pune",
     "experience": "0-2 yrs", "posted_on": "2026-01-01", "url": "u1"},
    {"id": "2", "title": "DATA ANALYST", "company": "Acme", "city": "pune",
     "experience": "Fresher", "posted_on": "2026-03-01", "url": "u2?utm_source=feed"},
    {"id": "3", "title": "Backend Developer", "company": "Beta", "city": "bangalore",
     "experience": "1-3 years", "posted_on": "2026-02-01", "url": "u3"},
    {"id": "4", "title": "Sales Executive", "company": "Gamma", "city": "Delhi",
     "experience": "3-5 years", "posted_on": "2026-04-01", "url": "u4"},
    {"id": "5", "title": "Frontend Developer", "company": "Delta", "city": "PUNE",
     "experience": "0 to 1 year", "posted_on": "2026-05-01", "url": "u5"},
    {"id": "6", "title": "Data Analyst", "company": "Epsilon", "city": "Mumbai",
     "experience": "0-1 years", "posted_on": "not-a-date", "url": "u6"},
    {"id": "7", "title": "Data Analyst", "company": "Zeta", "city": "Pune",
     "experience": "2+ years", "posted_on": "2026-06-01", "url": "u7"},
    {"id": "8", "title": "Data Analyst", "company": "Eta", "city": "Pune",
     "experience": "0-1 years", "posted_on": None, "url": "u8"},
]


def ids(result):
    return [job["id"] for job in result]


def test_search_city_only_is_case_insensitive_and_normalizes_output():
    result = search(JOBS, city="pune")
    assert ids(result) == ["5", "1", "8"]
    assert {job["city"] for job in result} == {"Pune"}


def test_search_title_only_matches_case_and_inner_whitespace():
    assert ids(search(JOBS, role_contains="  data   ANALYST ")) == ["1", "6", "8"]


def test_search_combined_city_and_role():
    assert ids(search(JOBS, city="PUNE", role_contains="analyst")) == ["1", "8"]


def test_search_alias_city_matches_stored_spelling():
    result = search(JOBS, city="Bangalore", role_contains="developer")
    assert ids(result) == ["3"]
    assert result[0]["city"] == "Bengaluru"


def test_search_fresher_only_false_includes_experienced_jobs():
    assert ids(search(JOBS, city="Pune", fresher_only=False)) == ["7", "5", "1", "8"]


def test_search_sorts_newest_first_and_invalid_dates_last():
    assert ids(search(JOBS, fresher_only=False)) == ["7", "5", "4", "3", "1", "6", "8"]


def test_search_empty_results_for_unknown_city():
    assert search(JOBS, city="invalid-city") == []


def test_search_does_not_mutate_inputs_and_dedupes():
    before = copy.deepcopy(JOBS)
    result = search(JOBS, fresher_only=False)
    assert [job["id"] for job in result].count("2") == 0
    assert JOBS == before


def test_search_accepts_generator_and_empty_input():
    assert len(search((job for job in JOBS), city="Pune")) == 3
    assert search([]) == []


def test_fresher_feed_matches_default_search():
    assert fresher_feed(JOBS) == search(JOBS)


def test_fresher_filter_runs_before_dedupe_but_keeps_first_occurrence_otherwise():
    experienced = {"id": "e", "title": "Data Analyst", "company": "Acme", "city": "Pune",
                   "experience": "5+ years", "posted_on": "2026-01-01"}
    fresher = {"id": "f", "title": "Data Analyst", "company": "Acme", "city": "pune",
               "experience": "Fresher", "posted_on": "2026-02-01"}
    assert ids(search([experienced, fresher])) == ["f"]
    assert ids(search([experienced, fresher], fresher_only=False)) == ["e"]


def test_search_accepts_iso_datetime_and_rejects_trailing_garbage():
    jobs = [
        {"id": "dt", "title": "Dev", "company": "A", "city": "Pune",
         "experience": "Fresher", "posted_on": "2026-01-02T10:30:00Z", "url": "u1"},
        {"id": "bad", "title": "Dev", "company": "B", "city": "Pune",
         "experience": "Fresher", "posted_on": "2026-01-03garbage", "url": "u2"},
    ]
    assert ids(search(jobs)) == ["dt", "bad"]


def test_search_normalizes_timezone_offsets_by_utc_date():
    jobs = [
        {"id": "early", "title": "Dev", "company": "A", "city": "Pune",
         "experience": "Fresher", "posted_on": "2026-01-03T01:00:00+05:00", "url": "u1"},
        {"id": "late", "title": "Dev", "company": "B", "city": "Pune",
         "experience": "Fresher", "posted_on": "2026-01-02T23:00:00-05:00", "url": "u2"},
    ]
    assert ids(search(jobs)) == ["late", "early"]


def test_search_returns_independent_copies():
    result = search(JOBS, city="Pune")
    result[0]["city"] = "Mutated"
    assert all(job["city"] != "Mutated" for job in JOBS)
