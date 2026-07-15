"""Validate BAOS RFC 5545 calendar artifacts before publishing them."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from baos.calendar.ics import read_calendar_file, validate_calendar  # noqa: E402


def main() -> None:
    """Validate every ICS file in a directory and fail on the first error."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calendar-dir", type=Path, default=PROJECT_ROOT / "calendars")
    arguments = parser.parse_args()
    paths = sorted(arguments.calendar_dir.glob("*.ics"))
    if not paths:
        raise SystemExit(f"No .ics files found in {arguments.calendar_dir}")
    for path in paths:
        validate_calendar(read_calendar_file(path))
    print(f"Validated {len(paths)} RFC 5545 calendars in {arguments.calendar_dir}.")


if __name__ == "__main__":
    main()
