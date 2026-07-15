"""Merge BAOS calendar files into a deduplicated RFC 5545 master calendar."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from baos.calendar.merge import write_merged_calendar  # noqa: E402


def main() -> None:
    """Merge category calendars while excluding a pre-existing master by default."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calendar-dir", type=Path, default=PROJECT_ROOT / "calendars")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--include-master", action="store_true")
    arguments = parser.parse_args()
    output = arguments.output or arguments.calendar_dir / "master.ics"
    paths = sorted(arguments.calendar_dir.glob("*.ics"))
    paths = [path for path in paths if arguments.include_master or path != output]
    if not paths:
        raise SystemExit("No source calendars selected for merging")
    write_merged_calendar(output, "BAOS Master Calendar", paths)
    print(f"Merged {len(paths)} calendars into {output}.")


if __name__ == "__main__":
    main()
