"""Row-level cleaning rules. Every change, including normalizations, is recorded in quality_flags."""

import re

import pandas as pd

from software_jobs.transform import (
    parse_posted_date,
    parse_salary,
    standardize_title,
    standardize_work_setup,
)

HOURS_PER_YEAR = 2080
HOURLY_CUTOFF = 1_000
MIN_PLAUSIBLE = 20_000
MAX_PLAUSIBLE = 1_000_000

VALID_STATES = {"CA", "NY", "WA", "TX", "MA", "IL", "CO", "GA", "NC", "AZ", "MN", "US"}
STATE_ALIASES = {"calif": "CA", "new york": "NY"}
EXPERIENCE_LEVELS = {"Entry", "Mid", "Senior", "Lead/Manager"}

CITY_ALIASES = {
    "San Francisco": ["san francisco", "sf", "san fran", "san francisco, ca"],
    "New York": ["new york", "nyc", "new york city"],
    "Seattle": ["seattle", "seattle wa"],
    "Austin": ["austin", "austin, tx"],
    "Boston": ["boston", "boston ma"],
    "Chicago": ["chicago", "chcago"],
    "Denver": ["denver"],
    "Atlanta": ["atlanta", "atl"],
    "Raleigh": ["raleigh", "raleigh-durham"],
    "Dallas": ["dallas", "dallas-fort worth"],
    "Phoenix": ["phoenix"],
    "Minneapolis": ["minneapolis", "minneapolis-st paul"],
    "Remote": ["remote"],
}
CITY_LOOKUP = {alias: canon for canon, aliases in CITY_ALIASES.items() for alias in aliases}

# Splits on ; , | and " / " (spaces required, so CI/CD stays intact)
SKILL_SPLIT = re.compile(r"\s*(?:;|,|\||\s/\s)\s*")


def _clean_text(value) -> str:
    return " ".join(str(value).split())


def resolve_city(value) -> tuple[str, bool]:
    text = _clean_text(value)
    canon = CITY_LOOKUP.get(text.lower())
    if canon:
        return canon, True
    return (text or "Unknown"), False


def resolve_state(value) -> tuple[str, bool]:
    text = _clean_text(value)
    if text.upper() in VALID_STATES:
        return text.upper(), True
    alias = STATE_ALIASES.get(text.lower())
    if alias:
        return alias, True
    return "Unknown", False


def _normalize_salary(value: float | None, flags: set[str]) -> float | None:
    if value is None:
        return None
    if 0 < value < HOURLY_CUTOFF:
        value *= HOURS_PER_YEAR
        flags.add("hourly_converted")
    if value > MAX_PLAUSIBLE:
        corrected = value / 10
        if MIN_PLAUSIBLE <= corrected <= MAX_PLAUSIBLE:
            value = corrected
            flags.add("decimal_corrected")
        else:
            flags.add("salary_removed")
            return None
    if not (MIN_PLAUSIBLE <= value <= MAX_PLAUSIBLE):
        flags.add("salary_removed")
        return None
    return value


def clean_salary_pair(min_raw, max_raw) -> tuple[float | None, float | None, set[str]]:
    """Return (min, max, flags). Converts hourly rates, fixes 10x typos, and swaps reversed ranges."""
    flags: set[str] = set()
    low = _normalize_salary(parse_salary(min_raw), flags)
    high = _normalize_salary(parse_salary(max_raw), flags)
    if low is None or high is None:
        flags.add("salary_incomplete")
    elif low > high:
        low, high = high, low
        flags.add("min_max_swapped")
    return low, high, flags


def clean_record(rec: dict) -> dict:
    """Clean one raw row (all values as strings) and return the cleaned row as a dict."""
    flags: set[str] = set()

    raw_date = str(rec["posted_date"]).strip()
    ts = parse_posted_date(rec["posted_date"])
    if pd.isna(ts):
        posted, year, quarter = "", pd.NA, ""
        flags.add("date_unparseable")
    else:
        posted = ts.strftime("%Y-%m-%d")
        year = ts.year
        quarter = f"Q{(ts.month - 1) // 3 + 1}"
        if raw_date != posted:
            flags.add("date_reformatted")

    raw_title = str(rec["job_title"])
    title = _clean_text(raw_title)
    if title:
        job_title = standardize_title(title)
        if job_title != raw_title:
            flags.add("title_normalized")
    else:
        job_title = "Unknown"
        flags.add("title_missing")

    company = _clean_text(rec["company"])
    if not company:
        company = "Unknown"
        flags.add("company_missing")

    city, city_ok = resolve_city(rec["city"])
    if not city_ok:
        flags.add("city_unmapped")
    elif city != str(rec["city"]):
        flags.add("city_normalized")

    state, state_ok = resolve_state(rec["state"])
    if not state_ok:
        flags.add("state_unmapped")
    elif state != str(rec["state"]):
        flags.add("state_normalized")

    raw_setup = str(rec["work_setup"])
    work_setup = standardize_work_setup(raw_setup)
    if city == "Remote" and work_setup != "Remote":
        work_setup = "Unknown"
        flags.add("work_setup_conflict")
    if work_setup == "Unknown":
        flags.add("work_setup_unknown")
    elif work_setup != raw_setup:
        flags.add("work_setup_normalized")

    level = _clean_text(rec["experience_level"])
    if level not in EXPERIENCE_LEVELS:
        level = "Unknown"
        flags.add("level_unknown")

    raw_skills = _clean_text(rec["skills"])
    parts = [p for p in SKILL_SPLIT.split(raw_skills) if p]
    skills = list(dict.fromkeys(parts))
    if not skills:
        flags.add("skills_missing")
    elif "; ".join(skills) != raw_skills:
        flags.add("skills_reformatted")

    min_sal, max_sal, salary_flags = clean_salary_pair(rec["min_salary"], rec["max_salary"])
    flags |= salary_flags

    raw_source = str(rec["source"])
    source = _clean_text(raw_source).lower() or "unknown"
    if source != raw_source:
        flags.add("source_normalized")

    return {
        "job_id": _clean_text(rec["job_id"]),
        "posted_date": posted,
        "year": year,
        "quarter": quarter,
        "job_title": job_title,
        "company": company,
        "city": city,
        "state": state,
        "work_setup": work_setup,
        "experience_level": level,
        "skills": "; ".join(skills),
        "min_salary": min_sal,
        "max_salary": max_sal,
        "salary_period": "Yearly",
        "source": source,
        "quality_flags": ";".join(sorted(flags)),
    }
