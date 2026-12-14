"""Raw data as immutable batches. Each CSV in the raw folder is one batch, registered once."""

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from software_jobs.checksum import sha256_file

MANIFEST_COLUMNS = ["batch_id", "file_name", "sha256", "row_count", "registered_at", "status", "note"]
ACTIVE = "active"
RETIRED = "retired"
DEFAULT_MANIFEST = Path("docs/batch_manifest.csv")


class BatchIntegrityError(RuntimeError):
    """Raised when an active batch has changed or gone missing."""


def load_manifest(manifest_path: Path) -> pd.DataFrame:
    if not manifest_path.exists():
        return pd.DataFrame(columns=MANIFEST_COLUMNS)
    manifest = pd.read_csv(manifest_path, dtype=str, keep_default_na=False)
    for col in MANIFEST_COLUMNS:
        if col not in manifest.columns:
            manifest[col] = ACTIVE if col == "status" else ""
    return manifest[MANIFEST_COLUMNS]


def sync_manifest(raw_dir: Path, manifest_path: Path) -> pd.DataFrame:
    """Verify active batches, then register any new CSV files in file-name order."""
    manifest = load_manifest(manifest_path)
    files = {p.name: p for p in sorted(raw_dir.glob("*.csv"))}

    for _, entry in manifest.iterrows():
        if entry["status"] == RETIRED:
            continue  # retired batches may be deleted; the manifest keeps their record
        path = files.get(entry["file_name"])
        if path is None:
            raise BatchIntegrityError(
                f"Active batch {entry['file_name']} is missing from {raw_dir}."
            )
        if sha256_file(path) != entry["sha256"]:
            raise BatchIntegrityError(
                f"Active batch {entry['file_name']} has changed. Batches are immutable: "
                "put new rows in a new file instead."
            )

    registered = set(manifest["file_name"])
    timestamp = datetime.now(UTC).isoformat(timespec="seconds")
    new_rows = []
    for name, path in files.items():
        if name in registered:
            continue
        number = len(manifest) + len(new_rows) + 1  # IDs are never reused
        new_rows.append({
            "batch_id": f"B{number:03d}",
            "file_name": name,
            "sha256": sha256_file(path),
            "row_count": len(pd.read_csv(path, dtype=str, keep_default_na=False)),
            "registered_at": timestamp,
            "status": ACTIVE,
            "note": "",
        })

    if new_rows:
        manifest = pd.concat(
            [manifest, pd.DataFrame(new_rows, columns=MANIFEST_COLUMNS)], ignore_index=True
        )
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest.to_csv(manifest_path, index=False)
    return manifest


def retire_batch(manifest_path: Path, file_name: str, reason: str) -> None:
    """Mark a batch retired. Its row and hash stay in the manifest as a record."""
    if not reason.strip():
        raise ValueError("A reason is required to retire a batch.")
    manifest = load_manifest(manifest_path)
    matches = manifest["file_name"] == file_name
    if not matches.any():
        raise ValueError(f"{file_name} is not a registered batch.")
    manifest.loc[matches, "status"] = RETIRED
    manifest.loc[matches, "note"] = reason.strip()
    manifest.to_csv(manifest_path, index=False)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Manage raw data batches.")
    sub = parser.add_subparsers(dest="command", required=True)
    retire = sub.add_parser("retire", help="Mark a batch retired and keep its manifest record.")
    retire.add_argument("file_name")
    retire.add_argument("--reason", required=True)
    retire.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args(argv)

    retire_batch(args.manifest, args.file_name, args.reason)
    print(f"Retired {args.file_name}. Its manifest record is kept.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
