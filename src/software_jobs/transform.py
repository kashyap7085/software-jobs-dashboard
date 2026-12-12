import re

import pandas as pd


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
    """Parse ISO, US, and day-month-name dates. Returns NaT when the value is unparseable."""
    return pd.to_datetime(str(value).strip(), errors="coerce", format="mixed")
