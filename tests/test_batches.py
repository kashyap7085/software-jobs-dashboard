import pandas as pd
import pytest

from software_jobs.batches import BatchIntegrityError, retire_batch, sync_manifest
from software_jobs.checksum import sha256_file
from software_jobs.schemas import RAW_COLUMNS


def _write(path, rows=1):
    pd.DataFrame([{c: "x" for c in RAW_COLUMNS}] * rows, columns=RAW_COLUMNS).to_csv(
        path, index=False
    )


def _setup(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    return raw, tmp_path / "manifest.csv"


def test_new_files_are_registered_in_name_order(tmp_path):
    raw, manifest_path = _setup(tmp_path)
    _write(raw / "2026-02-01_b.csv")
    _write(raw / "2026-01-01_a.csv")
    manifest = sync_manifest(raw, manifest_path)
    assert list(manifest["file_name"]) == ["2026-01-01_a.csv", "2026-02-01_b.csv"]
    assert list(manifest["batch_id"]) == ["B001", "B002"]
    assert set(manifest["status"]) == {"active"}


def test_already_registered_files_are_not_added_twice(tmp_path):
    raw, manifest_path = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv")
    sync_manifest(raw, manifest_path)
    assert len(sync_manifest(raw, manifest_path)) == 1


def test_new_batch_gets_next_id(tmp_path):
    raw, manifest_path = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv")
    sync_manifest(raw, manifest_path)
    _write(raw / "2026-03-01_c.csv")
    manifest = sync_manifest(raw, manifest_path)
    assert list(manifest["batch_id"]) == ["B001", "B002"]


def test_changed_active_batch_is_rejected(tmp_path):
    raw, manifest_path = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv")
    sync_manifest(raw, manifest_path)
    _write(raw / "2026-01-01_a.csv", rows=2)
    with pytest.raises(BatchIntegrityError, match="has changed"):
        sync_manifest(raw, manifest_path)


def test_missing_active_batch_is_rejected(tmp_path):
    raw, manifest_path = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv")
    sync_manifest(raw, manifest_path)
    (raw / "2026-01-01_a.csv").unlink()
    with pytest.raises(BatchIntegrityError, match="is missing"):
        sync_manifest(raw, manifest_path)


def test_retired_batch_can_be_deleted_and_keeps_its_record(tmp_path):
    raw, manifest_path = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv")
    sync_manifest(raw, manifest_path)
    retire_batch(manifest_path, "2026-01-01_a.csv", "provenance unknown")
    (raw / "2026-01-01_a.csv").unlink()
    manifest = sync_manifest(raw, manifest_path)
    assert list(manifest["status"]) == ["retired"]
    assert list(manifest["note"]) == ["provenance unknown"]
    assert len(manifest["sha256"].iloc[0]) == 64


def test_retired_batch_is_not_registered_again(tmp_path):
    raw, manifest_path = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv")
    sync_manifest(raw, manifest_path)
    retire_batch(manifest_path, "2026-01-01_a.csv", "provenance unknown")
    assert len(sync_manifest(raw, manifest_path)) == 1


def test_retire_rejects_unregistered_file(tmp_path):
    with pytest.raises(ValueError, match="not a registered batch"):
        retire_batch(tmp_path / "manifest.csv", "2026-01-01_a.csv", "reason")


def test_retire_requires_a_reason(tmp_path):
    raw, manifest_path = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv")
    sync_manifest(raw, manifest_path)
    with pytest.raises(ValueError, match="reason"):
        retire_batch(manifest_path, "2026-01-01_a.csv", "   ")


def test_manifest_without_status_column_loads_as_active(tmp_path):
    raw, manifest_path = _setup(tmp_path)
    _write(raw / "2026-01-01_a.csv")
    digest = sha256_file(raw / "2026-01-01_a.csv")
    manifest_path.write_text(
        "batch_id,file_name,sha256,row_count,registered_at\n"
        f"B001,2026-01-01_a.csv,{digest},1,2026-01-01T00:00:00+00:00\n",
        encoding="utf-8",
    )
    manifest = sync_manifest(raw, manifest_path)
    assert list(manifest["status"]) == ["active"]
