"""Synchronise reviewed official data, monitor sources, and regenerate calendars."""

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
    """Run the safe BAOS recruitment-update pipeline."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database-path", type=Path, default=PROJECT_ROOT / "data" / "baos.db"
    )
    parser.add_argument(
        "--output-dir", type=Path, default=PROJECT_ROOT / "calendars"
    )
    parser.add_argument(
        "--check-live",
        action="store_true",
        help="Fetch registered official sources and record content changes.",
    )
    arguments = parser.parse_args()

    database = RecruitmentDatabase(arguments.database_path)
    database.initialise()
    database.seed_bodies(PROJECT_ROOT / "data" / "recruitment_bodies.json")
    database.seed_official_cycles(PROJECT_ROOT / "data" / "official_recruitment_cycles.json")
    source_count = database.sync_official_sources()
    if arguments.check_live:
        results = check_official_sources(database)
        failures = sum(result.error is not None for result in results)
        changed = sum(result.changed is True for result in results)
        print(f"Checked {len(results)} official sources: {changed} changed, {failures} unavailable.")
    generated = generate_calendar_set(database, arguments.output_dir)
    print(f"Updated {source_count} approved sources and generated {len(generated)} calendars.")


if __name__ == "__main__":
    main()
