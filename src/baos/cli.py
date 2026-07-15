"""Command-line entry point reserved for BAOS automation commands."""

from __future__ import annotations

import argparse
from pathlib import Path

from baos import __version__
from baos.calendar.recruitment import generate_calendar_set
from baos.planning.certifications import (
    CertificationPlanSettings,
    generate_certification_plan,
)
from baos.planning.current_affairs import (
    CurrentAffairsPlanSettings,
    generate_current_affairs_plan,
)
from baos.planning.mock import MockPlanSettings, generate_mock_plan
from baos.planning.study import StudyPlanSettings, generate_study_plan
from baos.recruitment.database import RecruitmentDatabase
from baos.recruitment.updater import check_official_sources


def main() -> None:
    """Run BAOS maintenance commands."""
    parser = argparse.ArgumentParser(prog="baos")
    parser.add_argument("--version", action="version", version=__version__)
    subparsers = parser.add_subparsers(dest="command")
    initialise = subparsers.add_parser(
        "init-recruitment-db", help="Create and seed the official recruitment database"
    )
    initialise.add_argument(
        "--database-path", type=Path, default=Path("data") / "baos.db"
    )
    generate = subparsers.add_parser(
        "generate-calendars", help="Generate RFC 5545 calendars from verified data"
    )
    generate.add_argument(
        "--database-path", type=Path, default=Path("data") / "baos.db"
    )
    generate.add_argument("--output-dir", type=Path, default=Path("calendars"))
    update = subparsers.add_parser(
        "update-recruitment", help="Sync reviewed official data and regenerate calendars"
    )
    update.add_argument("--database-path", type=Path, default=Path("data") / "baos.db")
    update.add_argument("--output-dir", type=Path, default=Path("calendars"))
    update.add_argument("--check-live", action="store_true")
    study = subparsers.add_parser(
        "generate-study-plan", help="Generate daily through two-year study plans"
    )
    study.add_argument("--database-path", type=Path, default=Path("data") / "baos.db")
    study.add_argument("--output-dir", type=Path, default=Path("calendars"))
    study.add_argument("--start-date", default=None, help="ISO date; defaults to today")
    study.add_argument("--duration-days", type=int, default=730)
    study.add_argument("--weekday-hours", type=int, default=3)
    study.add_argument("--weekend-hours", type=int, default=5)
    mock = subparsers.add_parser(
        "generate-mock-plan", help="Generate mock-test and previous-year-paper plans"
    )
    mock.add_argument("--database-path", type=Path, default=Path("data") / "baos.db")
    mock.add_argument("--output-dir", type=Path, default=Path("calendars"))
    mock.add_argument("--start-date", default=None, help="ISO date; defaults to today")
    mock.add_argument("--duration-days", type=int, default=730)
    current_affairs = subparsers.add_parser(
        "generate-current-affairs-plan", help="Generate official-source current-affairs reminders"
    )
    current_affairs.add_argument(
        "--database-path", type=Path, default=Path("data") / "baos.db"
    )
    current_affairs.add_argument("--output-dir", type=Path, default=Path("calendars"))
    current_affairs.add_argument("--start-date", default=None, help="ISO date; defaults to today")
    current_affairs.add_argument("--duration-days", type=int, default=730)
    certification = subparsers.add_parser(
        "generate-certification-plan", help="Generate certification tracking and roadmap events"
    )
    certification.add_argument(
        "--database-path", type=Path, default=Path("data") / "baos.db"
    )
    certification.add_argument("--output-dir", type=Path, default=Path("calendars"))
    certification.add_argument("--start-date", default=None, help="ISO date; defaults to today")
    certification.add_argument("--duration-days", type=int, default=730)
    certification_status = subparsers.add_parser(
        "set-certification-status", help="Update user progress for a certification"
    )
    certification_status.add_argument("code", choices=["JAIIB", "CAIIB", "NISM", "NCFM"])
    certification_status.add_argument(
        "status", choices=["not_started", "in_progress", "completed", "paused"]
    )
    certification_status.add_argument("--database-path", type=Path, default=Path("data") / "baos.db")
    certification_status.add_argument("--target-date", default=None, help="Optional ISO target date")
    certification_status.add_argument("--notes", default=None)
    arguments = parser.parse_args()

    if arguments.command == "init-recruitment-db":
        database = RecruitmentDatabase(arguments.database_path)
        database.initialise()
        body_count = database.seed_bodies(Path("data") / "recruitment_bodies.json")
        cycle_count = database.seed_official_cycles(
            Path("data") / "official_recruitment_cycles.json"
        )
        print(
            f"Initialised {arguments.database_path} with {body_count} official recruiting "
            f"bodies and {cycle_count} verified recruitment cycles."
        )
    if arguments.command == "generate-calendars":
        generated = generate_calendar_set(
            RecruitmentDatabase(arguments.database_path), arguments.output_dir
        )
        print(f"Generated {len(generated)} RFC 5545 calendars in {arguments.output_dir}.")
    if arguments.command == "update-recruitment":
        database = RecruitmentDatabase(arguments.database_path)
        database.initialise()
        database.seed_bodies(Path("data") / "recruitment_bodies.json")
        database.seed_official_cycles(Path("data") / "official_recruitment_cycles.json")
        source_count = database.sync_official_sources()
        if arguments.check_live:
            results = check_official_sources(database)
            failures = sum(result.error is not None for result in results)
            changed = sum(result.changed is True for result in results)
            print(f"Checked {len(results)} official sources: {changed} changed, {failures} unavailable.")
        generated = generate_calendar_set(database, arguments.output_dir)
        print(f"Updated {source_count} approved sources and generated {len(generated)} calendars.")
    if arguments.command == "generate-study-plan":
        from datetime import date

        start_date = date.fromisoformat(arguments.start_date) if arguments.start_date else date.today()
        database = RecruitmentDatabase(arguments.database_path)
        database.initialise()
        event_count = generate_study_plan(
            database,
            StudyPlanSettings(
                start_date=start_date,
                duration_days=arguments.duration_days,
                weekday_hours=arguments.weekday_hours,
                weekend_hours=arguments.weekend_hours,
            ),
        )
        generated = generate_calendar_set(database, arguments.output_dir)
        print(f"Generated {event_count} study-plan events and {len(generated)} calendars.")
    if arguments.command == "generate-mock-plan":
        from datetime import date

        start_date = date.fromisoformat(arguments.start_date) if arguments.start_date else date.today()
        database = RecruitmentDatabase(arguments.database_path)
        database.initialise()
        event_count = generate_mock_plan(
            database,
            MockPlanSettings(
                start_date=start_date, duration_days=arguments.duration_days
            ),
        )
        generated = generate_calendar_set(database, arguments.output_dir)
        print(f"Generated {event_count} mock-test events and {len(generated)} calendars.")
    if arguments.command == "generate-current-affairs-plan":
        from datetime import date

        start_date = date.fromisoformat(arguments.start_date) if arguments.start_date else date.today()
        database = RecruitmentDatabase(arguments.database_path)
        database.initialise()
        event_count = generate_current_affairs_plan(
            database,
            CurrentAffairsPlanSettings(
                start_date=start_date, duration_days=arguments.duration_days
            ),
        )
        generated = generate_calendar_set(database, arguments.output_dir)
        print(f"Generated {event_count} current-affairs events and {len(generated)} calendars.")
    if arguments.command == "generate-certification-plan":
        from datetime import date

        start_date = date.fromisoformat(arguments.start_date) if arguments.start_date else date.today()
        database = RecruitmentDatabase(arguments.database_path)
        database.initialise()
        database.seed_certifications(Path("data") / "certifications.json")
        event_count = generate_certification_plan(
            database,
            CertificationPlanSettings(
                start_date=start_date, duration_days=arguments.duration_days
            ),
        )
        generated = generate_calendar_set(database, arguments.output_dir)
        print(f"Generated {event_count} certification events and {len(generated)} calendars.")
    if arguments.command == "set-certification-status":
        database = RecruitmentDatabase(arguments.database_path)
        database.initialise()
        database.seed_certifications(Path("data") / "certifications.json")
        database.update_certification_status(
            arguments.code, arguments.status, arguments.target_date, arguments.notes
        )
        print(f"Updated {arguments.code} certification status to {arguments.status}.")


if __name__ == "__main__":
    main()
