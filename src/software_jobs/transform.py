import re
from datetime import datetime

import pandas as pd

# Each pattern maps to exactly one format. Nothing is guessed.
_DATE_PATTERNS = [
    (re.compile(r"^\d{4}-\d{2}-\d{2}$"), "%Y-%m-%d"),        # 2021-11-04
    (re.compile(r"^\d{2}-\d{2}-\d{4}$"), "%d-%m-%Y"),        # 04-11-2021, day first
    (re.compile(r"^\d{2}/\d{2}/\d{4}$"), "%m/%d/%Y"),        # 11/04/2021, month first
    (re.compile(r"^\d{2}-[A-Za-z]{3}-\d{2}$"), "%d-%b-%y"),  # 26-Oct-22
    (re.compile(r"^\d{2}-[A-Za-z]{3}-\d{4}$"), "%d-%b-%Y"),  # 26-Oct-2022
    (re.compile(r"^[A-Za-z]{3} \d{2} \d{4}$"), "%b %d %Y"),  # Nov 05 2025
]


def parse_salary(value) -> float | None:
    """Convert values like '178,000', '$178k', or 'N/A' to a float, or None if unusable."""
    if value is None:
        return None
    s = str(value).strip().replace(",", "").replace("$", "")
    if s == "" or s.lower() in {"n/a", "null", "none", "nan"}:
        return None
    try:
        if s.lower().endswith("k"):
            return float(s[:-1]) * 1000
        return float(s)
    except ValueError:
        return None


def standardize_work_setup(value) -> str:
    """Map messy work-setup labels to Remote, Hybrid, Onsite, or Unknown."""
    key = re.sub(r"[^a-z]", "", str(value).lower())
    mapping = {
        "remote": "Remote",
        "remot": "Remote",
        "hybrid": "Hybrid",
        "hybridremote": "Hybrid",
        "onsite": "Onsite",
    }
    return mapping.get(key, "Unknown")


def standardize_title(value) -> str:
    """Collapse whitespace, fix known typos, and title-case all-lowercase titles."""
    s = " ".join(str(value).split())
    s = re.sub(r"enginer", "engineer", s, flags=re.IGNORECASE)
    s = re.sub(r"develper", "developer", s, flags=re.IGNORECASE)
    if s == s.lower():
        s = s.title()
    return s


def parse_posted_date(value) -> pd.Timestamp:
    """Parse a date using the format its pattern implies. Returns NaT if unreadable or invalid."""
    text = str(value).strip()
    for pattern, fmt in _DATE_PATTERNS:
        if pattern.match(text):
            try:
                return pd.Timestamp(datetime.strptime(text, fmt))
            except ValueError:
                return pd.NaT  # e.g. 31-02-2024 is not a real date
    return pd.NaT


def check_numeric_date_conventions(values: pd.Series) -> None:
    """Stop the run if a batch contradicts the day-first (dd-mm-yyyy) or month-first (mm/dd/yyyy) rule."""
    hyphen = values[values.str.match(r"^\d{2}-\d{2}-\d{4}$")].str.split("-", expand=True)
    if not hyphen.empty and (hyphen[1].astype(int) > 12).any():
        raise RuntimeError(
            "Batch has dd-mm-yyyy dates with a month above 12, so the day-first rule does not hold."
        )
    slash = values[values.str.match(r"^\d{2}/\d{2}/\d{4}$")].str.split("/", expand=True)
    if not slash.empty and (slash[0].astype(int) > 12).any():
        raise RuntimeError(
            "Batch has mm/dd/yyyy dates with a day above 12 in the first position, "
            "so the month-first rule does not hold."
        )
