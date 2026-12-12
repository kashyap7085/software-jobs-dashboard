import argparse
import sys
from pathlib import Path

from software_jobs.checksum import sha256_file
from software_jobs.config import get_settings

DEFAULT_MANIFEST = Path("docs/raw_data_manifest.sha256")


def write_manifest(raw_path: Path, manifest_path: Path) -> str:
    """Record the raw file's SHA-256 in a manifest, in the same format as sha256sum."""
    digest = sha256_file(raw_path)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(f"{digest}  {raw_path.name}\n", encoding="utf-8")
    return digest


def verify_manifest(raw_path: Path, manifest_path: Path) -> bool:
    """Return True only if the raw file still matches the recorded hash."""
    expected = manifest_path.read_text(encoding="utf-8").split()[0]
    return sha256_file(raw_path) == expected


def main() -> int:
    parser = argparse.ArgumentParser(description="Record or verify the raw data checksum.")
    parser.add_argument("command", choices=["record", "verify"])
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()

    raw_path = get_settings().raw_data_path
    if args.command == "record":
        digest = write_manifest(raw_path, args.manifest)
        print(f"Recorded {digest} for {raw_path}")
        return 0

    if verify_manifest(raw_path, args.manifest):
        print("OK: raw file matches the manifest.")
        return 0
    print("FAILED: raw file has changed since the manifest was recorded.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
