from software_jobs.checksum import sha256_file


def test_sha256_is_stable_and_detects_changes(tmp_path):
    f = tmp_path / "sample.csv"
    f.write_text("job_id,title\n1,Engineer\n", encoding="utf-8")
    first = sha256_file(f)
    assert first == sha256_file(f)

    f.write_text("job_id,title\n1,Engineer \n", encoding="utf-8")
    assert sha256_file(f) != first
