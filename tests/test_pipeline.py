import pandas as pd

from software_jobs.pipeline import run
from software_jobs.schemas import RAW_COLUMNS


def _row(job_id, **overrides):
    base = {col: "" for col in RAW_COLUMNS}
    base.update({
        "job_id": job_id, "posted_date": "2024-03-15", "job_title": "software engineer",
        "company": "Acme", "city": "nyc", "state": "NY", "work_setup": "remote",
        "experience_level": "Mid", "skills": "Python; SQL", "min_salary": "150000",
        "max_salary": "170000", "salary_period": "Yearly", "source": "linkedin",
    })
    base.update(overrides)
    return base


def _write(path, rows):
    pd.DataFrame(rows, columns=RAW_COLUMNS).to_csv(path, index=False)


def _run(tmp_path):
    return run(
        tmp_path / "raw", tmp_path / "manifest.csv",
        tmp_path / "clean.csv", tmp_path / "report.md",
    )


def _setup(tmp_path):
    (tmp_path / "raw").mkdir()
    return tmp_path / "raw"


def test_exact_duplicates_and_unmapped_city_in_one_batch(tmp_path):
    raw = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv", [_row("J1"), _row("J1"), _row("J2", city="Gotham")])
    stats = _run(tmp_path)

    assert stats["raw_rows"] == 3
    assert stats["exact_duplicates_removed"] == 1
    assert stats["clean_rows"] == 2
    out = pd.read_csv(tmp_path / "clean.csv", dtype={"job_id": str, "source_batch": str})
    assert set(out["job_id"]) == {"J1", "J2"}
    assert set(out["source_batch"]) == {"B001"}
    assert "city_unmapped" in out.loc[out["job_id"] == "J2", "quality_flags"].iloc[0]


def test_newer_batch_replaces_same_job_id(tmp_path):
    raw = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv", [_row("J1", max_salary="170000"), _row("J2")])
    _run(tmp_path)

    _write(raw / "2026-02-01_b.csv", [_row("J1", max_salary="180000"), _row("J3")])
    stats = _run(tmp_path)

    assert stats["superseded_by_newer_batch"] == 1
    assert stats["clean_rows"] == 3
    out = pd.read_csv(tmp_path / "clean.csv", dtype={"job_id": str, "source_batch": str})
    j1 = out.loc[out["job_id"] == "J1"].iloc[0]
    assert j1["max_salary"] == 180000
    assert j1["source_batch"] == "B002"


def test_identical_row_in_later_batch_is_removed(tmp_path):
    raw = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv", [_row("J1")])
    _run(tmp_path)

    _write(raw / "2026-02-01_b.csv", [_row("J1")])
    stats = _run(tmp_path)

    assert stats["exact_duplicates_removed"] == 1
    assert stats["clean_rows"] == 1
    out = pd.read_csv(tmp_path / "clean.csv", dtype={"job_id": str, "source_batch": str})
    assert out["source_batch"].iloc[0] == "B001"
