"""Load the validated clean CSV into PostgreSQL. Tables are rebuilt in one transaction."""

import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from software_jobs.checksum import sha256_file
from software_jobs.config import get_settings
from software_jobs.database import make_engine

JOB_COLUMNS = [
    "job_id", "posted_date", "year", "quarter", "job_title", "company", "city", "state",
    "work_setup", "experience_level", "skills", "min_salary", "max_salary",
    "salary_period", "source", "quality_flags", "source_batch",
]

DDL = [
    """
    CREATE TABLE IF NOT EXISTS jobs (
        job_id           text PRIMARY KEY,
        posted_date      date,
        year             smallint,
        quarter          varchar(2),
        job_title        text NOT NULL,
        company          text NOT NULL,
        city             varchar(60) NOT NULL,
        state            varchar(10) NOT NULL,
        work_setup       varchar(10) NOT NULL
            CHECK (work_setup IN ('Remote', 'Hybrid', 'Onsite', 'Unknown')),
        experience_level varchar(20) NOT NULL
            CHECK (experience_level IN ('Entry', 'Mid', 'Senior', 'Lead/Manager', 'Unknown')),
        skills           text,
        min_salary       numeric(12, 2),
        max_salary       numeric(12, 2),
        salary_period    varchar(10) NOT NULL,
        source           varchar(50) NOT NULL,
        quality_flags    text,
        source_batch     varchar(10) NOT NULL,
        CHECK (min_salary IS NULL OR max_salary IS NULL OR min_salary <= max_salary)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS job_skills (
        job_id text NOT NULL REFERENCES jobs (job_id) ON DELETE CASCADE,
        skill  varchar(60) NOT NULL,
        PRIMARY KEY (job_id, skill)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS load_runs (
        run_id        bigserial PRIMARY KEY,
        loaded_at     timestamptz NOT NULL DEFAULT now(),
        source_file   text NOT NULL,
        sha256        char(64) NOT NULL,
        jobs_loaded   integer NOT NULL,
        skills_loaded integer NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS jobs_year_idx ON jobs (year)",
    "CREATE INDEX IF NOT EXISTS job_skills_skill_idx ON job_skills (skill)",
]


def explode_skills(raw: pd.DataFrame) -> pd.DataFrame:
    """One row per job and skill. Cleaning already normalized delimiters to '; '."""
    pairs = []
    for job_id, skills in zip(raw["job_id"], raw["skills"]):
        for skill in dict.fromkeys(s.strip() for s in skills.split(";") if s.strip()):
            pairs.append((job_id, skill))
    return pd.DataFrame(pairs, columns=["job_id", "skill"])


def to_jobs_frame(raw: pd.DataFrame) -> pd.DataFrame:
    """Convert the text clean file to database types. Blank values become None (NULL)."""
    parsed = pd.to_datetime(raw["posted_date"], format="%Y-%m-%d", errors="coerce")
    bad = (raw["posted_date"] != "") & parsed.isna()
    if bad.any():
        raise ValueError(f"{int(bad.sum())} posted_date values are not YYYY-MM-DD.")

    frame = pd.DataFrame({
        "job_id": raw["job_id"],
        "posted_date": [None if pd.isna(d) else d.date() for d in parsed],
        "year": [None if y == "" else int(float(y)) for y in raw["year"]],
        "quarter": [None if q == "" else q for q in raw["quarter"]],
        "job_title": raw["job_title"],
        "company": raw["company"],
        "city": raw["city"],
        "state": raw["state"],
        "work_setup": raw["work_setup"],
        "experience_level": raw["experience_level"],
        "skills": raw["skills"],
        "min_salary": [None if v == "" else float(v) for v in raw["min_salary"]],
        "max_salary": [None if v == "" else float(v) for v in raw["max_salary"]],
        "salary_period": raw["salary_period"],
        "source": raw["source"],
        "quality_flags": raw["quality_flags"],
        "source_batch": raw["source_batch"],
    })
    return frame[JOB_COLUMNS]


def load_clean_csv(engine: Engine, path: Path) -> dict:
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    jobs = to_jobs_frame(raw)
    if not jobs["job_id"].is_unique:
        raise ValueError("job_id is not unique in the clean file.")
    skills = explode_skills(raw)
    digest = sha256_file(path)

    with engine.begin() as conn:
        for statement in DDL:
            conn.execute(text(statement))
        conn.execute(text("TRUNCATE job_skills, jobs"))
        jobs.to_sql("jobs", conn, if_exists="append", index=False, chunksize=1000, method="multi")
        skills.to_sql(
            "job_skills", conn, if_exists="append", index=False, chunksize=1000, method="multi"
        )
        conn.execute(
            text(
                "INSERT INTO load_runs (source_file, sha256, jobs_loaded, skills_loaded) "
                "VALUES (:file, :digest, :jobs, :skills)"
            ),
            {"file": path.name, "digest": digest, "jobs": len(jobs), "skills": len(skills)},
        )
    return {"jobs": len(jobs), "skills": len(skills), "sha256": digest}


def main() -> int:
    settings = get_settings()
    result = load_clean_csv(make_engine(settings), settings.clean_data_path)
    print(f"Loaded {result['jobs']:,} jobs and {result['skills']:,} skill rows.")
    print(f"Source SHA-256: {result['sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())