import pandas as pd
import pytest

from software_jobs.transform import (
    parse_posted_date,
    parse_salary,
    standardize_title,
    standardize_work_setup,
)


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("178000", 178000.0),
        ("178,000", 178000.0),
        ("$178k", 178000.0),
        ("N/A", None),
        ("null", None),
        ("", None),
        ("abc", None),
    ],
)
def test_parse_salary(raw, expected):
    assert parse_salary(raw) == expected


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Remote", "Remote"),
        ("remot", "Remote"),
        ("on-site", "Onsite"),
        ("Hybrid/Remote", "Hybrid"),
        ("N/A", "Unknown"),
    ],
)
def test_standardize_work_setup(raw, expected):
    assert standardize_work_setup(raw) == expected


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("  software   engineer ", "Software Engineer"),
        ("QA Engineer", "QA Engineer"),
        ("backend enginer", "Backend Engineer"),
        ("frontend develper", "Frontend Developer"),
    ],
)
def test_standardize_title(raw, expected):
    assert standardize_title(raw) == expected


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("2021-11-04", pd.Timestamp("2021-11-04")),
        ("03/15/2024", pd.Timestamp("2024-03-15")),
        ("15-Mar-2024", pd.Timestamp("2024-03-15")),
    ],
)
def test_parse_posted_date(raw, expected):
    assert parse_posted_date(raw) == expected


def test_parse_posted_date_returns_nat_for_garbage():
    assert pd.isna(parse_posted_date("not a date"))
