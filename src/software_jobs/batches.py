"""Raw data as immutable batches. Each CSV in the raw folder is one batch, registered once."""

from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from software_jobs.checksum import sha256_file

MANIFEST_COLUMNS = ["batch_id", "file_name", "sha256", "row_count", "registered_at"]


class BatchIntegrityError(RuntimeError):
    """Raised when a registered batch has changed or gone missing."""


def load_manifest(manifest_path: Path) -> pd.DataFrame:
    if not manifest_path.exists():
        return pd.DataFrame(columns=MANIFEST_COLUMNS)
    return pd.read_csv(manifest_path, dtype=str, keep_default_na=False)


def sync_manifest(raw_dir: Path, manifest_path: Path) -> pd.DataFrame:
    """Verify registered batches, then register any new CSV files in file-name order."""
    manifest = load_manifest(manifest_path)
    files = {p.name: p for p in sorted(raw_dir.glob("*.csv"))}

    for _, entry in manifest.iterrows():
        path = files.get(entry["file_name"])
        if path is None:
            raise BatchIntegrityError(
                f"Registered batch {entry['file_name']} is missing from {raw_dir}."
            )
        if sha256_file(path) != entry["sha256"]:
            raise BatchIntegrityError(
                f"Registered batch {entry['file_name']} has changed. Batches are immutable: "
                "put new rows in a new file instead."
            )

    registered = set(manifest["file_name"])
    timestamp = datetime.now(UTC).isoformat(timespec="seconds")
    new_rows = []
    for name, path in files.items():
        if name in registered:
            continue
        number = len(manifest) + len(new_rows) + 1
        new_rows.append({
            "batch_id": f"B{number:03d}",
            "file_name": name,
            "sha256": sha256_file(path),
            "row_count": len(pd.read_csv(path, dtype=str, keep_default_na=False)),
            "registered_at": timestamp,
        })

    if new_rows:
        manifest = pd.concat(
            [manifest, pd.DataFrame(new_rows, columns=MANIFEST_COLUMNS)], ignore_index=True
        )
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest.to_csv(manifest_path, index=False)
    return manifest
