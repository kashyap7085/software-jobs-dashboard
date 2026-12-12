import pandas as pd

from software_jobs.integrity import write_manifest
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


def test_pipeline_removes_duplicates_and_writes_outputs(tmp_path):
    raw = tmp_path / "raw.csv"
    rows = [_row("J1"), _row("J1"), _row("J2", city="Gotham")]
    pd.DataFrame(rows, columns=RAW_COLUMNS).to_csv(raw, index=False)
    manifest = tmp_path / "manifest.sha256"
    write_manifest(raw, manifest)

    clean = tmp_path / "clean.csv"
    report = tmp_path / "report.md"
    stats = run(raw, manifest, clean, report)

    assert stats["raw_rows"] == 3
    assert stats["exact_duplicates_removed"] == 1
    assert stats["clean_rows"] == 2
    assert report.exists()

    out = pd.read_csv(clean, dtype=str, keep_default_na=False)
    assert set(out["job_id"]) == {"J1", "J2"}
    assert "city_unmapped" in out.loc[out["job_id"] == "J2", "quality_flags"].iloc[0]
