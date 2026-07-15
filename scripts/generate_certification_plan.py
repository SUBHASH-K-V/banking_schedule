"""Generate BAOS certification tracker events and integrated calendars."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from baos.calendar.recruitment import generate_calendar_set  # noqa: E402
from baos.planning.certifications import (  # noqa: E402
    CertificationPlanSettings,
    generate_certification_plan,
)
from baos.recruitment.database import RecruitmentDatabase  # noqa: E402


def main() -> None:
    """Seed certification references, persist roadmap events, and write calendars."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database-path", type=Path, default=PROJECT_ROOT / "data" / "baos.db")
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "calendars")
    parser.add_argument("--start-date", type=date.fromisoformat, default=date.today())
    parser.add_argument("--duration-days", type=int, default=730)
    arguments = parser.parse_args()

    database = RecruitmentDatabase(arguments.database_path)
    database.initialise()
    database.seed_certifications(PROJECT_ROOT / "data" / "certifications.json")
    event_count = generate_certification_plan(
        database,
        CertificationPlanSettings(
            start_date=arguments.start_date, duration_days=arguments.duration_days
        ),
    )
    generated = generate_calendar_set(database, arguments.output_dir)
    print(f"Generated {event_count} certification events and {len(generated)} calendars.")


if __name__ == "__main__":
    main()
