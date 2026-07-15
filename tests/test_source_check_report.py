"""Source-monitor report content tests."""

import json
from pathlib import Path

from scripts.export_source_check_report import main


def test_source_report_exports_registered_sources(tmp_path: Path, monkeypatch: object) -> None:
    """The monitoring report is machine-readable and contains all trusted sources."""
    from baos.recruitment.database import RecruitmentDatabase

    database_path = tmp_path / "baos.db"
    database = RecruitmentDatabase(database_path)
    database.initialise()
    database.seed_bodies(Path(__file__).parents[1] / "data" / "recruitment_bodies.json")
    database.seed_official_cycles(
        Path(__file__).parents[1] / "data" / "official_recruitment_cycles.json"
    )
    database.sync_official_sources()
    output = tmp_path / "report.json"
    monkeypatch.setattr(
        "sys.argv",
        [
            "export_source_check_report.py",
            "--database-path",
            str(database_path),
            "--output",
            str(output),
        ],
    )  # type: ignore[attr-defined]

    main()

    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["source_count"] == 23
    assert len(report["sources"]) == 23
