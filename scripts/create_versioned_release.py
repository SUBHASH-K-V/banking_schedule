"""Create a versioned BAOS calendar release with checksums and release notes."""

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
    """Package validated calendar artifacts for the installed BAOS version."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default=__version__)
    parser.add_argument("--calendar-dir", type=Path, default=PROJECT_ROOT / "calendars")
    parser.add_argument("--release-dir", type=Path, default=PROJECT_ROOT / "releases")
    arguments = parser.parse_args()
    if arguments.version != __version__:
        raise SystemExit(
            f"Requested release {arguments.version} does not match installed version {__version__}."
        )
    calendars = sorted(arguments.calendar_dir.glob("*.ics"))
    if not calendars:
        raise SystemExit(f"No calendars found in {arguments.calendar_dir}")
    destination = arguments.release_dir / f"v{arguments.version}"
    destination.mkdir(parents=True, exist_ok=True)
    files: list[dict[str, str]] = []
    for calendar in calendars:
        validate_calendar(read_calendar_file(calendar))
        target = destination / calendar.name
        shutil.copy2(calendar, target)
        files.append({"name": target.name, "sha256": _sha256(target)})
    release_notes = PROJECT_ROOT / "docs" / "RELEASE_NOTES_v1.0.0.md"
    if release_notes.exists():
        shutil.copy2(release_notes, destination / "RELEASE_NOTES.md")
        files.append({"name": "RELEASE_NOTES.md", "sha256": _sha256(destination / "RELEASE_NOTES.md")})
    manifest = {
        "project": "Banking Aspirant OS",
        "version": arguments.version,
        "generated_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
        "calendar_file_count": len(calendars),
        "files": files,
    }
    (destination / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Created versioned release {destination} with {len(calendars)} validated calendars.")


def _sha256(path: Path) -> str:
    """Calculate a SHA-256 digest without loading an artifact into memory."""
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(64 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    main()
