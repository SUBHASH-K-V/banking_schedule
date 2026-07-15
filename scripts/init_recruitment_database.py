"""Initialise BAOS's local recruitment database from reviewed official sources."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from baos.recruitment.database import RecruitmentDatabase  # noqa: E402


def main() -> None:
    """Create and seed the database without downloading unverified data."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database-path",
        type=Path,
        default=PROJECT_ROOT / "data" / "baos.db",
        help="SQLite database path (default: data/baos.db)",
    )
    arguments = parser.parse_args()

    database = RecruitmentDatabase(arguments.database_path)
    database.initialise()
    body_count = database.seed_bodies(PROJECT_ROOT / "data" / "recruitment_bodies.json")
    cycle_count = database.seed_official_cycles(
        PROJECT_ROOT / "data" / "official_recruitment_cycles.json"
    )
    print(
        f"Initialised {arguments.database_path} with {body_count} official recruiting "
        f"bodies and {cycle_count} verified recruitment cycles."
    )


if __name__ == "__main__":
    main()
