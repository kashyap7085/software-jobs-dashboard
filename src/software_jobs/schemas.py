import pandera.pandas as pa

RAW_COLUMNS = [
    "job_id", "posted_date", "job_title", "company", "city", "state",
    "work_setup", "experience_level", "skills", "min_salary", "max_salary",
    "salary_period", "source",
]

# Raw data is read as text, so every column is str. Blanks are allowed here
# because cleaning is responsible for handling them.
RAW_SCHEMA = pa.DataFrameSchema(
    {name: pa.Column(str, nullable=True) for name in RAW_COLUMNS},
    strict=True,
)
