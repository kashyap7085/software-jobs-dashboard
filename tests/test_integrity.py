from software_jobs.integrity import verify_manifest, write_manifest


def test_manifest_verifies_unchanged_file(tmp_path):
    raw = tmp_path / "raw.csv"
    raw.write_text("a,b\n1,2\n", encoding="utf-8")
    manifest = tmp_path / "manifest.sha256"
    write_manifest(raw, manifest)
    assert verify_manifest(raw, manifest)


def test_manifest_detects_changed_file(tmp_path):
    raw = tmp_path / "raw.csv"
    raw.write_text("a,b\n1,2\n", encoding="utf-8")
    manifest = tmp_path / "manifest.sha256"
    write_manifest(raw, manifest)
    raw.write_text("a,b\n1,3\n", encoding="utf-8")
    assert not verify_manifest(raw, manifest)
