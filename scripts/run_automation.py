"""Run the BAOS official-data and calendar automation pipeline."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from baos.calendar.recruitment import generate_calendar_set  # noqa: E402
from baos.recruitment.database import RecruitmentDatabase  # noqa: E402
from baos.recruitment.updater import check_official_sources  # noqa: E402


def main() -> None:
    """Refresh reviewed data, optionally check live sources, and validate calendars."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database-path", type=Path, default=PROJECT_ROOT / "data" / "baos.db")
    parser.add_argument("--calendar-dir", type=Path, default=PROJECT_ROOT / "calendars")
    parser.add_argument("--check-live", action="store_true")
    arguments = parser.parse_args()
    database = RecruitmentDatabase(arguments.database_path)
    database.initialise()
    database.seed_bodies(PROJECT_ROOT / "data" / "recruitment_bodies.json")
    database.seed_official_cycles(PROJECT_ROOT / "data" / "official_recruitment_cycles.json")
    database.seed_certifications(PROJECT_ROOT / "data" / "certifications.json")
    source_count = database.sync_official_sources()
    if arguments.check_live:
        results = check_official_sources(database)
        print(f"Checked {len(results)} official sources.")
    generated = generate_calendar_set(database, arguments.calendar_dir)
    from baos.calendar.ics import read_calendar_file, validate_calendar

    for path in generated.values():
        validate_calendar(read_calendar_file(path))
    print(f"Automation complete: {source_count} approved sources and {len(generated)} validated calendars.")


if __name__ == "__main__":
    main()
