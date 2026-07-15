"""Create a reproducible yearly calendar release with a SHA-256 manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from baos import __version__  # noqa: E402
from baos.calendar.ics import read_calendar_file, validate_calendar  # noqa: E402


def main() -> None:
    """Copy validated calendar artifacts into a named yearly release directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--calendar-dir", type=Path, default=PROJECT_ROOT / "calendars")
    parser.add_argument("--release-dir", type=Path, default=PROJECT_ROOT / "releases")
    arguments = parser.parse_args()
    sources = sorted(arguments.calendar_dir.glob("*.ics"))
    if not sources:
        raise SystemExit(f"No calendars found in {arguments.calendar_dir}")
    destination = arguments.release_dir / str(arguments.year)
    destination.mkdir(parents=True, exist_ok=True)
    manifest_files: list[dict[str, str]] = []
    for source in sources:
        content = read_calendar_file(source)
        validate_calendar(content)
        target = destination / source.name
        shutil.copy2(source, target)
        manifest_files.append({"name": source.name, "sha256": _sha256(target)})
    manifest = {
        "project": "Banking Aspirant OS",
        "version": __version__,
        "year": arguments.year,
        "generated_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
        "files": manifest_files,
    }
    (destination / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Created release {destination} with {len(manifest_files)} validated calendars.")


def _sha256(path: Path) -> str:
    """Return the content SHA-256 digest of one release artifact."""
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(64 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    main()
