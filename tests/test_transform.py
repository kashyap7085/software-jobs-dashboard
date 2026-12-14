import pandas as pd
import pytest

from software_jobs.transform import (
    check_numeric_date_conventions,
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
        ("2021-11-04", "2021-11-04"),
        ("04-11-2021", "2021-11-04"),  # day first: 4 November
        ("11/04/2021", "2021-11-04"),  # month first: 4 November
        ("26-Oct-22", "2022-10-26"),
        ("26-Oct-2022", "2022-10-26"),
        ("Nov 05 2025", "2025-11-05"),
    ],
)
def test_parse_posted_date_uses_each_format_explicitly(raw, expected):
    assert parse_posted_date(raw) == pd.Timestamp(expected)


def test_day_above_12_is_never_swapped_into_month():
    assert parse_posted_date("13-08-2025") == pd.Timestamp("2025-08-13")


def test_invalid_calendar_date_is_nat():
    assert pd.isna(parse_posted_date("31-02-2024"))


def test_unrecognized_text_is_nat():
    assert pd.isna(parse_posted_date("not a date"))


def test_consistent_batch_passes_convention_check():
    check_numeric_date_conventions(pd.Series(["04-11-2021", "13-08-2025", "11/04/2021"]))


def test_hyphen_month_above_12_stops_the_run():
    with pytest.raises(RuntimeError):
        check_numeric_date_conventions(pd.Series(["04-13-2021"]))


def test_slash_day_above_12_in_first_position_stops_the_run():
    with pytest.raises(RuntimeError):
        check_numeric_date_conventions(pd.Series(["13/04/2021"]))
