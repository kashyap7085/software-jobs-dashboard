import pandera.pandas as pa
from pandera import Check

from software_jobs.cleaning import EXPERIENCE_LEVELS, MAX_PLAUSIBLE, MIN_PLAUSIBLE, VALID_STATES

CLEAN_COLUMNS = [
    "job_id", "posted_date", "year", "quarter", "job_title", "company", "city", "state",
    "work_setup", "experience_level", "skills", "min_salary", "max_salary",
    "salary_period", "source", "quality_flags",
]

_salary_check = Check.in_range(MIN_PLAUSIBLE, MAX_PLAUSIBLE)

CLEAN_SCHEMA = pa.DataFrameSchema(
    {
        "job_id": pa.Column(str, unique=True),
        "posted_date": pa.Column(str, checks=Check.str_matches(r"^(\d{4}-\d{2}-\d{2})?$")),
        "year": pa.Column(nullable=True),
        "quarter": pa.Column(str, checks=Check.str_matches(r"^(Q[1-4])?$")),
        "job_title": pa.Column(str, checks=Check.str_length(min_value=1)),
        "company": pa.Column(str, checks=Check.str_length(min_value=1)),
        "city": pa.Column(str, checks=Check.str_length(min_value=1)),
        "state": pa.Column(str, checks=Check.isin(sorted(VALID_STATES | {"Unknown"}))),
        "work_setup": pa.Column(
            str, checks=Check.isin(["Remote", "Hybrid", "Onsite", "Unknown"])
        ),
        "experience_level": pa.Column(
            str, checks=Check.isin(sorted(EXPERIENCE_LEVELS | {"Unknown"}))
        ),
        "skills": pa.Column(str),
        "min_salary": pa.Column(float, nullable=True, checks=_salary_check),
        "max_salary": pa.Column(float, nullable=True, checks=_salary_check),
        "salary_period": pa.Column(str, checks=Check.isin(["Yearly"])),
        "source": pa.Column(str),
        "quality_flags": pa.Column(str),
    },
    strict=True,
)
