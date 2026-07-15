"""Recruitment database and provenance policy tests."""

from pathlib import Path

import pytest

from baos.recruitment.database import (
    AWAITING_OFFICIAL_NOTIFICATION,
    OFFICIALLY_ANNOUNCED,
    RecruitmentCycleInput,
    RecruitmentDatabase,
)

SEED_PATH = Path(__file__).parents[1] / "data" / "recruitment_bodies.json"


def test_seed_contains_all_target_recruitment_bodies(tmp_path: Path) -> None:
    """The local seed covers every recruitment body in the BAOS scope."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()

    assert database.seed_bodies(SEED_PATH) == 19
    assert {body.code for body in database.list_bodies()} == {
        "AIC", "EPFO", "EXIM", "GIC", "IBPS", "IFCI", "IFSCA", "IRDAI",
        "LIC", "NABARD", "NHB", "NIACL", "OICL", "PFRDA", "RBI", "SBI",
        "SEBI", "SIDBI", "UIIC",
    }


def test_awaiting_cycle_is_permitted_without_dates(tmp_path: Path) -> None:
    """Unknown dates retain an explicit, non-speculative status."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()
    database.seed_bodies(SEED_PATH)

    database.add_cycle(
        RecruitmentCycleInput(
            body_code="IBPS",
            title="PO/MT Recruitment",
            recruitment_year="2026-27",
            notification_status=AWAITING_OFFICIAL_NOTIFICATION,
            official_source_url="https://www.ibps.in/",
        )
    )

    assert database.list_cycles()[0]["notification_status"] == AWAITING_OFFICIAL_NOTIFICATION


def test_official_seed_preserves_tentative_dates(tmp_path: Path) -> None:
    """Officially tentative dates are retained rather than silently made confirmed."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()
    database.seed_bodies(SEED_PATH)

    database.seed_official_cycles(
        Path(__file__).parents[1] / "data" / "official_recruitment_cycles.json"
    )

    assistant_prelims = [
        row
        for row in database.list_milestones()
        if row["cycle_title"] == "Assistant" and row["code"] == "preliminary_exam"
    ]
    assert assistant_prelims[0]["date_confidence"] == "official_tentative"


def test_source_registry_contains_only_trusted_seeded_sources(tmp_path: Path) -> None:
    """Automatic checks operate only on official body pages and notices."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()
    database.seed_bodies(SEED_PATH)
    database.seed_official_cycles(
        Path(__file__).parents[1] / "data" / "official_recruitment_cycles.json"
    )

    assert database.sync_official_sources() == 23
    assert len(database.list_official_sources()) == 23


def test_dated_cycle_requires_an_official_notification_link(tmp_path: Path) -> None:
    """No date can enter BAOS without an official notification URL."""
    database = RecruitmentDatabase(tmp_path / "baos.db")
    database.initialise()
    database.seed_bodies(SEED_PATH)

    with pytest.raises(ValueError, match="notification URL"):
        database.add_cycle(
            RecruitmentCycleInput(
                body_code="IBPS",
                title="PO/MT Recruitment",
                recruitment_year="2026-27",
                notification_status=OFFICIALLY_ANNOUNCED,
                official_source_url="https://www.ibps.in/",
                notification_date="2026-07-13",
            )
        )
