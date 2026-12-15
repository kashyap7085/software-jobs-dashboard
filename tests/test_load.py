from datetime import date

import pandas as pd

from software_jobs.load import JOB_COLUMNS, explode_skills, to_jobs_frame


def _row(**overrides):
    base = {col: "" for col in JOB_COLUMNS}
    base.update({
        "job_id": "J1", "posted_date": "2024-03-15", "year": "2024", "quarter": "Q1",
        "job_title": "Software Engineer", "company": "Acme", "city": "New York",
        "state": "NY", "work_setup": "Remote", "experience_level": "Mid",
        "skills": "Python; SQL", "min_salary": "150000.0", "max_salary": "170000.0",
        "salary_period": "Yearly", "source": "linkedin", "source_batch": "B002",
    })
    base.update(overrides)
    return base


def _frame(**overrides):
    return pd.DataFrame([_row(**overrides)], dtype=str)


def test_explode_skills_splits_and_removes_duplicates():
    out = explode_skills(_frame(skills="Python; SQL; Python"))
    assert sorted(out["skill"]) == ["Python", "SQL"]


def test_blank_skills_produce_no_rows():
    assert len(explode_skills(_frame(skills=""))) == 0


def test_to_jobs_frame_converts_types():
    out = to_jobs_frame(_frame())
    assert out.loc[0, "posted_date"] == date(2024, 3, 15)
    assert out.loc[0, "year"] == 2024
    assert out.loc[0, "min_salary"] == 150000.0


def test_blank_values_become_null():
    out = to_jobs_frame(_frame(posted_date="", year="", quarter="", min_salary=""))
    assert out.loc[0, "posted_date"] is None
    assert out.loc[0, "year"] is None
    assert out.loc[0, "quarter"] is None
    assert pd.isna(out.loc[0, "min_salary"])


def test_non_iso_date_is_rejected():
    import pytest

    with pytest.raises(ValueError, match="not YYYY-MM-DD"):
        to_jobs_frame(_frame(posted_date="03/15/2024"))