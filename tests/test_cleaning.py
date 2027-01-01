import pandas as pd
import pytest

from software_jobs.clean_schema import CLEAN_COLUMNS, CLEAN_SCHEMA
from software_jobs.cleaning import clean_record, clean_salary_pair


def _raw(**overrides):
    base = {
        "job_id": "J1", "posted_date": "2024-03-15", "job_title": "Software Engineer",
        "company": "Acme", "city": "New York", "state": "NY", "work_setup": "Remote",
        "experience_level": "Mid", "skills": "Python; SQL", "min_salary": "150000",
        "max_salary": "170000", "salary_period": "Yearly", "source": "linkedin",
    }
    base.update(overrides)
    return base


def _flags(out):
    return set(out["quality_flags"].split(";")) - {""}


def test_hourly_rate_is_converted():
    low, high, flags = clean_salary_pair("40.38", "178000")
    assert low == pytest.approx(40.38 * 2080)
    assert high == 178000
    assert flags == {"hourly_converted"}


def test_decimal_shift_is_corrected():
    _low, high, flags = clean_salary_pair("100000", "1780000")
    assert high == 178000
    assert flags == {"decimal_corrected"}


def test_reversed_range_is_swapped():
    assert clean_salary_pair("180000", "150000")[:2] == (150000, 180000)


def test_missing_salary_is_flagged_not_guessed():
    low, high, flags = clean_salary_pair("", "150000")
    assert low is None and high == 150000
    assert "salary_incomplete" in flags


def test_clean_input_has_no_flags():
    assert clean_record(_raw())["quality_flags"] == ""


def test_messy_values_are_standardized_and_flagged():
    out = clean_record(_raw(
        job_id=" J000001 ", posted_date="03/15/2024", job_title="backend enginer",
        company="", city="nyc", state="New York ", work_setup="on-site",
        skills="Python; SQL | Docker / AWS", max_salary="$190k", source="Indeed ",
    ))
    assert out["job_id"] == "J000001"
    assert out["posted_date"] == "2024-03-15"
    assert (out["year"], out["quarter"]) == (2024, "Q1")
    assert out["job_title"] == "Backend Engineer"
    assert out["company"] == "Unknown"
    assert out["city"] == "New York"
    assert out["state"] == "NY"
    assert out["work_setup"] == "Onsite"
    assert out["skills"] == "Python; SQL; Docker; AWS"
    assert out["max_salary"] == 190000
    assert out["source"] == "indeed"
    assert {
        "company_missing", "title_normalized", "date_reformatted", "city_normalized",
        "state_normalized", "work_setup_normalized", "skills_reformatted",
        "source_normalized",
    } <= _flags(out)


def test_unmapped_city_is_flagged():
    assert "city_unmapped" in _flags(clean_record(_raw(city="Gotham")))


def test_unparseable_date_is_flagged():
    out = clean_record(_raw(posted_date="not a date"))
    assert out["posted_date"] == ""
    assert "date_unparseable" in _flags(out)


def test_clean_record_passes_clean_schema():
    df = pd.DataFrame([clean_record(_raw())], columns=CLEAN_COLUMNS)
    CLEAN_SCHEMA.validate(df)

def test_remote_city_with_non_remote_label_is_flagged_as_conflict():
    out = clean_record(_raw(city="Remote", state="US", work_setup="On-site"))
    assert out["work_setup"] == "Unknown"
    assert "work_setup_conflict" in _flags(out)
