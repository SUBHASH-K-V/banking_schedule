"""Generate RFC 5545 BAOS calendars from the verified recruitment database."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from baos.calendar.recruitment import generate_calendar_set  # noqa: E402
from baos.recruitment.database import RecruitmentDatabase  # noqa: E402


def main() -> None:
    """Generate standalone and merged calendar artifacts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database-path", type=Path, default=PROJECT_ROOT / "data" / "baos.db"
    )
    parser.add_argument(
        "--output-dir", type=Path, default=PROJECT_ROOT / "calendars"
    )
    arguments = parser.parse_args()
    generated = generate_calendar_set(
        RecruitmentDatabase(arguments.database_path), arguments.output_dir
    )
    print(f"Generated {len(generated)} RFC 5545 calendars in {arguments.output_dir}.")


if __name__ == "__main__":
    main()
