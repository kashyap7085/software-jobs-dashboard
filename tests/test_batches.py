import pandas as pd

from software_jobs.batches import BatchIntegrityError, sync_manifest
from software_jobs.schemas import RAW_COLUMNS


def _write(path, rows=1):
    pd.DataFrame([{c: "x" for c in RAW_COLUMNS}] * rows, columns=RAW_COLUMNS).to_csv(
        path, index=False
    )


def test_new_files_are_registered_in_name_order(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    _write(raw / "2026-02-01_b.csv")
    _write(raw / "2026-01-01_a.csv")
    manifest = sync_manifest(raw, tmp_path / "manifest.csv")
    assert list(manifest["file_name"]) == ["2026-01-01_a.csv", "2026-02-01_b.csv"]
    assert list(manifest["batch_id"]) == ["B001", "B002"]


def test_already_registered_files_are_not_added_twice(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    _write(raw / "2026-01-01_a.csv")
    manifest_path = tmp_path / "manifest.csv"
    sync_manifest(raw, manifest_path)
    assert len(sync_manifest(raw, manifest_path)) == 1


def test_new_batch_gets_next_id(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    _write(raw / "2026-01-01_a.csv")
    manifest_path = tmp_path / "manifest.csv"
    sync_manifest(raw, manifest_path)
    _write(raw / "2026-03-01_c.csv")
    manifest = sync_manifest(raw, manifest_path)
    assert list(manifest["batch_id"]) == ["B001", "B002"]


def test_changed_batch_is_rejected(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    _write(raw / "2026-01-01_a.csv")
    manifest_path = tmp_path / "manifest.csv"
    sync_manifest(raw, manifest_path)
    _write(raw / "2026-01-01_a.csv", rows=2)
    try:
        sync_manifest(raw, manifest_path)
    except BatchIntegrityError as exc:
        assert "has changed" in str(exc)
    else:
        raise AssertionError("expected BatchIntegrityError")


def test_missing_batch_is_rejected(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    _write(raw / "2026-01-01_a.csv")
    manifest_path = tmp_path / "manifest.csv"
    sync_manifest(raw, manifest_path)
    (raw / "2026-01-01_a.csv").unlink()
    try:
        sync_manifest(raw, manifest_path)
    except BatchIntegrityError as exc:
        assert "is missing" in str(exc)
    else:
        raise AssertionError("expected BatchIntegrityError")
