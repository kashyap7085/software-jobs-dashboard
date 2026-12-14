"""Raw batches -> one cleaned dataset, with lineage, integrity checks, and a report."""

import sys
from collections import Counter
from pathlib import Path

import pandas as pd

from software_jobs.batches import sync_manifest
from software_jobs.clean_schema import CLEAN_COLUMNS, CLEAN_SCHEMA
from software_jobs.cleaning import clean_record
from software_jobs.config import get_settings
from software_jobs.schemas import RAW_COLUMNS, RAW_SCHEMA
from software_jobs.transform import check_numeric_date_conventions

MANIFEST_PATH = Path("docs/batch_manifest.csv")
REPORT_PATH = Path("docs/cleaning_report.md")


def run(raw_dir: Path, manifest_path: Path, clean_path: Path, report_path: Path) -> dict:
    manifest = sync_manifest(raw_dir, manifest_path)
    manifest = manifest[manifest["status"] == "active"].reset_index(drop=True)
    if manifest.empty:
        raise RuntimeError(f"No raw CSV batches found in {raw_dir}.")

    frames = []
    for _, entry in manifest.iterrows():
        batch = pd.read_csv(raw_dir / entry["file_name"], dtype=str, keep_default_na=False)
        RAW_SCHEMA.validate(batch)
        check_numeric_date_conventions(batch["posted_date"])
        batch["batch_id"] = entry["batch_id"]
        frames.append(batch)
    combined = pd.concat(frames, ignore_index=True)

    # Exact copies are dropped, keeping the earliest batch that contains them.
    exact_dupes = combined.duplicated(subset=RAW_COLUMNS, keep="first")
    deduped = combined.loc[~exact_dupes]
    # Same job_id with different content: the latest batch wins.
    superseded = deduped.duplicated(subset=["job_id"], keep="last")
    current = deduped.loc[~superseded]

    records = [clean_record(row) for row in current.to_dict("records")]
    clean = pd.DataFrame(records, columns=CLEAN_COLUMNS)
    if not clean["job_id"].is_unique:
        raise RuntimeError("job_id is not unique after cleaning.")
    CLEAN_SCHEMA.validate(clean)
    clean["source_batch"] = current["batch_id"].to_numpy()

    clean_path.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(clean_path, index=False)

    flag_counts = Counter(f for s in clean["quality_flags"] for f in s.split(";") if f)
    stats = {
        "batches": manifest,
        "raw_rows": len(combined),
        "exact_duplicates_removed": int(exact_dupes.sum()),
        "superseded_by_newer_batch": int(superseded.sum()),
        "clean_rows": len(clean),
        "rows_per_batch": clean["source_batch"].value_counts().to_dict(),
        "flag_counts": flag_counts,
    }
    _write_report(stats, report_path)
    return stats


def _write_report(stats: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Cleaning Report",
        "",
        f"- Batches: {len(stats['batches'])}",
        f"- Raw rows across all batches: {stats['raw_rows']:,}",
        f"- Exact duplicates removed: {stats['exact_duplicates_removed']:,}",
        f"- Same job_id, newer batch kept: {stats['superseded_by_newer_batch']:,}",
        f"- Clean rows: {stats['clean_rows']:,}",
        "",
        "## Batches",
        "",
        "| Batch | File | Raw rows | Rows in clean output |",
        "|---|---|---|---|",
    ]
    for _, b in stats["batches"].iterrows():
        kept = stats["rows_per_batch"].get(b["batch_id"], 0)
        lines.append(f"| {b['batch_id']} | {b['file_name']} | {int(b['row_count']):,} | {kept:,} |")
    lines += [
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
        stats = run(settings.raw_dir, MANIFEST_PATH, settings.clean_data_path, REPORT_PATH)
    except RuntimeError as exc:
        print(f"FAILED: {exc}")
        return 1

    print(f"Batches: {len(stats['batches'])}")
    print(f"Raw rows across batches: {stats['raw_rows']:,}")
    print(f"Exact duplicates removed: {stats['exact_duplicates_removed']:,}")
    print(f"Same job_id, newer batch kept: {stats['superseded_by_newer_batch']:,}")
    print(f"Clean rows: {stats['clean_rows']:,}")
    print(f"Wrote {settings.clean_data_path} and {REPORT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
