"""Raw CSV -> cleaned CSV, with an integrity check, schema validation, and a report."""

import sys
from collections import Counter
from pathlib import Path

import pandas as pd

from software_jobs.clean_schema import CLEAN_COLUMNS, CLEAN_SCHEMA
from software_jobs.cleaning import clean_record
from software_jobs.config import get_settings
from software_jobs.integrity import verify_manifest
from software_jobs.schemas import RAW_SCHEMA

MANIFEST_PATH = Path("docs/raw_data_manifest.sha256")
REPORT_PATH = Path("docs/cleaning_report.md")


def run(raw_path: Path, manifest_path: Path, clean_path: Path, report_path: Path) -> dict:
    if not verify_manifest(raw_path, manifest_path):
        raise RuntimeError("Raw file does not match its manifest. Refusing to clean.")

    raw = pd.read_csv(raw_path, dtype=str, keep_default_na=False)
    RAW_SCHEMA.validate(raw)

    deduped = raw.drop_duplicates()
    records = [clean_record(row) for row in deduped.to_dict("records")]
    clean = pd.DataFrame(records, columns=CLEAN_COLUMNS)

    if not clean["job_id"].is_unique:
        raise RuntimeError("job_id is not unique after removing exact duplicates.")
    CLEAN_SCHEMA.validate(clean)

    clean_path.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(clean_path, index=False)

    flag_counts = Counter(f for s in clean["quality_flags"] for f in s.split(";") if f)
    stats = {
        "raw_rows": len(raw),
        "exact_duplicates_removed": len(raw) - len(deduped),
        "clean_rows": len(clean),
        "flag_counts": flag_counts,
    }
    _write_report(stats, report_path)
    return stats


def _write_report(stats: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Cleaning Report",
        "",
        f"- Raw rows: {stats['raw_rows']:,}",
        f"- Exact duplicates removed: {stats['exact_duplicates_removed']:,}",
        f"- Clean rows: {stats['clean_rows']:,}",
        "",
        "A row can carry several flags, so flag counts can add up to more than the row count.",
        "",
        "| Flag | Rows |",
        "|---|---|",
    ]
    for flag, count in sorted(stats["flag_counts"].items()):
        lines.append(f"| {flag} | {count:,} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    settings = get_settings()
    try:
        stats = run(settings.raw_data_path, MANIFEST_PATH, settings.clean_data_path, REPORT_PATH)
    except RuntimeError as exc:
        print(f"FAILED: {exc}")
        return 1

    print(f"Raw rows: {stats['raw_rows']:,}")
    print(f"Exact duplicates removed: {stats['exact_duplicates_removed']:,}")
    print(f"Clean rows: {stats['clean_rows']:,}")
    print(f"Wrote {settings.clean_data_path} and {REPORT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
