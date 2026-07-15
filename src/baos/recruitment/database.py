"""SQLite persistence and provenance validation for recruitment data."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.parse import urlparse

AWAITING_OFFICIAL_NOTIFICATION = "awaiting_official_notification"
OFFICIALLY_ANNOUNCED = "officially_announced"
VALID_NOTIFICATION_STATUSES = {
    AWAITING_OFFICIAL_NOTIFICATION,
    OFFICIALLY_ANNOUNCED,
    "closed",
    "cancelled",
}
OFFICIAL_CONFIRMED = "official_confirmed"
OFFICIAL_TENTATIVE = "official_tentative"
VALID_DATE_CONFIDENCES = {OFFICIAL_CONFIRMED, OFFICIAL_TENTATIVE}


@dataclass(frozen=True, slots=True)
class RecruitmentBody:
    """A recruiting organisation whose official sources BAOS may trust."""

    code: str
    name: str
    official_website: str
    careers_url: str
    official_domains: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RecruitmentCycleInput:
    """Verified recruitment-cycle data accepted by the database."""

    body_code: str
    title: str
    recruitment_year: str | None
    notification_status: str
    official_source_url: str
    official_notification_url: str | None = None
    source_checked_at: str | None = None
    notification_date: str | None = None
    application_start_date: str | None = None
    application_end_date: str | None = None
    prelims_date: str | None = None
    mains_date: str | None = None
    interview_date: str | None = None
    selection_process: str | None = None
    eligibility: str | None = None
    salary: str | None = None
    notes: str | None = None


@dataclass(frozen=True, slots=True)
class RecruitmentMilestoneInput:
    """An individual official recruitment date with a declared confidence level."""

    body_code: str
    cycle_title: str
    recruitment_year: str | None
    code: str
    label: str
    starts_on: str
    date_confidence: str
    official_source_url: str
    ends_on: str | None = None
    source_checked_at: str | None = None
    description: str | None = None


@dataclass(frozen=True, slots=True)
class PlannedCalendarEventInput:
    """A non-recruitment event supplied by a BAOS planning module."""

    source_key: str
    calendar_name: str
    summary: str
    description: str
    starts_on: str
    status: str = "CONFIRMED"
    ends_on: str | None = None
    url: str | None = None
    categories: tuple[str, ...] = ("BAOS",)
    reminder_days: tuple[int, ...] = (7, 1)


@dataclass(frozen=True, slots=True)
class CertificationTrack:
    """Reference and user-progress data for a professional certification."""

    code: str
    name: str
    provider: str
    official_website: str
    official_schedule_status: str
    progress_status: str
    target_date: str | None
    notes: str | None


@dataclass(frozen=True, slots=True)
class StudyProfile:
    """User-owned inputs for the explainable adaptive study planner."""

    name: str
    exam_focus: str
    daily_minutes: int
    days_until_exam: int
    subject_scores: dict[str, int]


def utc_now() -> str:
    """Return an RFC 3339 UTC timestamp suitable for audit columns."""
    return datetime.now(UTC).replace(microsecond=0).isoformat()


class RecruitmentDatabase:
    """Repository for official recruitment information stored in SQLite.

    BAOS will never accept a dated or officially-announced cycle without a
    notification URL hosted by that body's explicitly trusted domain list.
    """

    def __init__(self, database_path: Path | str) -> None:
        self.database_path = Path(database_path)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Open a configured SQLite connection and close it deterministically."""
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialise(self) -> None:
        """Create the database schema if it is not already present."""
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        with self.connect() as connection:
            connection.executescript(schema)
            connection.execute(
                "INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES (?, ?)",
                (1, utc_now()),
            )
            connection.execute(
                "INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES (?, ?)",
                (2, utc_now()),
            )
            connection.execute(
                "INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES (?, ?)",
                (3, utc_now()),
            )
            connection.execute(
                "INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES (?, ?)",
                (4, utc_now()),
            )
            connection.execute(
                "INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES (?, ?)",
                (5, utc_now()),
            )
            connection.execute(
                "INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES (?, ?)",
                (6, utc_now()),
            )

    def seed_bodies(self, seed_path: Path) -> int:
        """Upsert official recruiting bodies from a reviewed local seed file."""
        raw_bodies = json.loads(seed_path.read_text(encoding="utf-8"))
        bodies = [
            RecruitmentBody(
                code=item["code"],
                name=item["name"],
                official_website=item["official_website"],
                careers_url=item["careers_url"],
                official_domains=tuple(item["official_domains"]),
            )
            for item in raw_bodies
        ]
        now = utc_now()
        with self.connect() as connection:
            connection.executemany(
                """
                INSERT INTO recruitment_bodies (
                    code, name, official_website, careers_url,
                    official_domains_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(code) DO UPDATE SET
                    name = excluded.name,
                    official_website = excluded.official_website,
                    careers_url = excluded.careers_url,
                    official_domains_json = excluded.official_domains_json,
                    updated_at = excluded.updated_at
                """,
                [
                    (
                        body.code,
                        body.name,
                        body.official_website,
                        body.careers_url,
                        json.dumps(body.official_domains),
                        now,
                        now,
                    )
                    for body in bodies
                ],
            )
        return len(bodies)

    def seed_official_cycles(self, seed_path: Path) -> int:
        """Upsert reviewed cycles and milestones from official notification records."""
        records = json.loads(seed_path.read_text(encoding="utf-8"))
        for record in records:
            milestones = record.pop("milestones")
            self.add_cycle(RecruitmentCycleInput(**record))
            for milestone in milestones:
                self.add_milestone(
                    RecruitmentMilestoneInput(
                        body_code=record["body_code"],
                        cycle_title=record["title"],
                        recruitment_year=record["recruitment_year"],
                        official_source_url=record["official_source_url"],
                        **milestone,
                    )
                )
        return len(records)

    def list_bodies(self) -> list[RecruitmentBody]:
        """Return all registered recruiting bodies in stable code order."""
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT code, name, official_website, careers_url, official_domains_json "
                "FROM recruitment_bodies ORDER BY code"
            ).fetchall()
        return [
            RecruitmentBody(
                code=row["code"],
                name=row["name"],
                official_website=row["official_website"],
                careers_url=row["careers_url"],
                official_domains=tuple(json.loads(row["official_domains_json"])),
            )
            for row in rows
        ]

    def sync_official_sources(self) -> int:
        """Register approved career pages and notification URLs for monitoring."""
        now = utc_now()
        with self.connect() as connection:
            body_rows = connection.execute(
                "SELECT id, code, careers_url FROM recruitment_bodies"
            ).fetchall()
            cycle_rows = connection.execute(
                """
                SELECT b.id AS body_id, b.code, c.title, c.official_source_url
                FROM recruitment_cycles AS c
                JOIN recruitment_bodies AS b ON b.id = c.recruitment_body_id
                """
            ).fetchall()
            records = [
                (row["id"], row["careers_url"], "career_page", f"{row['code']} careers")
                for row in body_rows
            ]
            records.extend(
                (
                    row["body_id"],
                    row["official_source_url"],
                    "notification",
                    f"{row['code']} - {row['title']}",
                )
                for row in cycle_rows
            )
            connection.executemany(
                """
                INSERT INTO official_sources (
                    recruitment_body_id, url, source_type, label, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(url) DO UPDATE SET
                    source_type = excluded.source_type,
                    label = excluded.label,
                    updated_at = excluded.updated_at
                """,
                [
                    (body_id, url, source_type, label, now, now)
                    for body_id, url, source_type, label in records
                ],
            )
        return len({record[1] for record in records})

    def list_official_sources(self) -> list[sqlite3.Row]:
        """Return the source registry in a stable order for updater runs."""
        with self.connect() as connection:
            return connection.execute(
                """
                SELECT s.*, b.code AS body_code, b.official_domains_json
                FROM official_sources AS s
                JOIN recruitment_bodies AS b ON b.id = s.recruitment_body_id
                ORDER BY b.code, s.source_type, s.url
                """
            ).fetchall()

    def record_source_check(
        self,
        source_id: int,
        *,
        http_status: int | None,
        content_sha256: str | None,
        error: str | None,
    ) -> None:
        """Persist a non-authoritative source-health check result."""
        now = utc_now()
        with self.connect() as connection:
            connection.execute(
                """
                UPDATE official_sources
                SET last_checked_at = ?, last_http_status = ?, last_content_sha256 = ?,
                    last_successful_at = CASE WHEN ? IS NULL THEN ? ELSE last_successful_at END,
                    last_error = ?, updated_at = ?
                WHERE id = ?
                """,
                (now, http_status, content_sha256, error, now, error, now, source_id),
            )

    def replace_planned_events(
        self, source: str, events: Sequence[PlannedCalendarEventInput]
    ) -> int:
        """Atomically replace all events emitted by one planner source."""
        if not source.strip():
            raise ValueError("Planner event source cannot be empty")
        now = utc_now()
        records: list[tuple[object, ...]] = []
        for event in events:
            if not event.calendar_name.strip() or not event.source_key.strip():
                raise ValueError("Planner event calendar and key cannot be empty")
            if event.status not in {"CONFIRMED", "TENTATIVE"}:
                raise ValueError("Planner event status must be CONFIRMED or TENTATIVE")
            starts_on = self._validate_iso_date(event.starts_on, "starts_on")
            if event.ends_on:
                ends_on = self._validate_iso_date(event.ends_on, "ends_on")
                if ends_on < starts_on:
                    raise ValueError("ends_on cannot precede starts_on")
            if any(days < 0 for days in event.reminder_days):
                raise ValueError("Reminder days must be zero or positive")
            records.append(
                (
                    source, event.source_key, event.calendar_name, event.summary,
                    event.description, event.url, event.starts_on, event.ends_on,
                    event.status, json.dumps(event.categories), json.dumps(event.reminder_days),
                    now, now,
                )
            )
        with self.connect() as connection:
            connection.execute("DELETE FROM planned_calendar_events WHERE source = ?", (source,))
            connection.executemany(
                """
                INSERT INTO planned_calendar_events (
                    source, source_key, calendar_name, summary, description, url,
                    starts_on, ends_on, status, categories_json, reminder_days_json,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                records,
            )
        return len(records)

    def list_planned_events(self) -> list[sqlite3.Row]:
        """Return planning events in calendar and date order for calendar emission."""
        with self.connect() as connection:
            return connection.execute(
                """
                SELECT * FROM planned_calendar_events
                ORDER BY calendar_name, starts_on, source, source_key
                """
            ).fetchall()

    def seed_certifications(self, seed_path: Path) -> int:
        """Upsert tracked certifications while preserving user progress settings."""
        records = json.loads(seed_path.read_text(encoding="utf-8"))
        now = utc_now()
        with self.connect() as connection:
            connection.executemany(
                """
                INSERT INTO certification_tracks (
                    code, name, provider, official_website, official_schedule_status,
                    progress_status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, 'not_started', ?, ?)
                ON CONFLICT(code) DO UPDATE SET
                    name = excluded.name,
                    provider = excluded.provider,
                    official_website = excluded.official_website,
                    official_schedule_status = excluded.official_schedule_status,
                    updated_at = excluded.updated_at
                """,
                [
                    (
                        item["code"], item["name"], item["provider"],
                        item["official_website"], item["official_schedule_status"], now, now,
                    )
                    for item in records
                ],
            )
        return len(records)

    def list_certification_tracks(self) -> list[CertificationTrack]:
        """Return all certification tracks in stable code order."""
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT code, name, provider, official_website, official_schedule_status,
                       progress_status, target_date, notes
                FROM certification_tracks ORDER BY code
                """
            ).fetchall()
        return [CertificationTrack(**dict(row)) for row in rows]

    def update_certification_status(
        self,
        code: str,
        progress_status: str,
        target_date: str | None = None,
        notes: str | None = None,
    ) -> None:
        """Update user-owned certification progress without changing official data."""
        valid_statuses = {"not_started", "in_progress", "completed", "paused"}
        if progress_status not in valid_statuses:
            raise ValueError("Unsupported certification progress status")
        if target_date:
            self._validate_iso_date(target_date, "target_date")
        with self.connect() as connection:
            result = connection.execute(
                """
                UPDATE certification_tracks
                SET progress_status = ?, target_date = ?, notes = ?, updated_at = ?
                WHERE code = ?
                """,
                (progress_status, target_date, notes, utc_now(), code),
            )
            if result.rowcount != 1:
                raise ValueError(f"Unknown certification: {code}")

    def upsert_study_profile(self, profile: StudyProfile) -> None:
        """Store a validated user profile for adaptive planning."""
        if not profile.name.strip() or not profile.exam_focus.strip():
            raise ValueError("Study profile name and exam focus cannot be empty")
        if not 30 <= profile.daily_minutes <= 960:
            raise ValueError("daily_minutes must be between 30 and 960")
        if not 1 <= profile.days_until_exam <= 1460:
            raise ValueError("days_until_exam must be between 1 and 1460")
        if not profile.subject_scores or any(
            not 0 <= score <= 100 for score in profile.subject_scores.values()
        ):
            raise ValueError("subject scores must be present and between 0 and 100")
        now = utc_now()
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO study_profiles (
                    name, exam_focus, daily_minutes, days_until_exam,
                    subject_scores_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    exam_focus = excluded.exam_focus,
                    daily_minutes = excluded.daily_minutes,
                    days_until_exam = excluded.days_until_exam,
                    subject_scores_json = excluded.subject_scores_json,
                    updated_at = excluded.updated_at
                """,
                (
                    profile.name, profile.exam_focus, profile.daily_minutes,
                    profile.days_until_exam, json.dumps(profile.subject_scores, sort_keys=True), now, now,
                ),
            )

    def get_study_profile(self, name: str) -> StudyProfile:
        """Retrieve a named study profile or fail explicitly when absent."""
        with self.connect() as connection:
            row = connection.execute(
                """
                SELECT name, exam_focus, daily_minutes, days_until_exam, subject_scores_json
                FROM study_profiles WHERE name = ?
                """,
                (name,),
            ).fetchone()
        if row is None:
            raise ValueError(f"Unknown study profile: {name}")
        return StudyProfile(
            name=row["name"], exam_focus=row["exam_focus"],
            daily_minutes=row["daily_minutes"], days_until_exam=row["days_until_exam"],
            subject_scores=json.loads(row["subject_scores_json"]),
        )

    def add_cycle(self, cycle: RecruitmentCycleInput) -> None:
        """Insert or update a recruitment cycle after provenance checks."""
        if cycle.notification_status not in VALID_NOTIFICATION_STATUSES:
            raise ValueError("Unsupported notification status")
        with self.connect() as connection:
            body = connection.execute(
                "SELECT id, official_domains_json FROM recruitment_bodies WHERE code = ?",
                (cycle.body_code,),
            ).fetchone()
            if body is None:
                raise ValueError(f"Unknown recruitment body: {cycle.body_code}")

            domains = tuple(json.loads(body["official_domains_json"]))
            self._validate_official_url(cycle.official_source_url, domains)
            has_dates = any(
                value is not None
                for value in (
                    cycle.notification_date,
                    cycle.application_start_date,
                    cycle.application_end_date,
                    cycle.prelims_date,
                    cycle.mains_date,
                    cycle.interview_date,
                )
            )
            if cycle.notification_status == OFFICIALLY_ANNOUNCED or has_dates:
                if not cycle.official_notification_url:
                    raise ValueError(
                        "Officially announced or dated cycles require an official notification URL"
                    )
                self._validate_official_url(cycle.official_notification_url, domains)

            now = utc_now()
            connection.execute(
                """
                INSERT INTO recruitment_cycles (
                    recruitment_body_id, title, recruitment_year, notification_status,
                    official_notification_url, official_source_url, source_checked_at,
                    notification_date, application_start_date, application_end_date,
                    prelims_date, mains_date, interview_date, selection_process,
                    eligibility, salary, notes, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(recruitment_body_id, title, recruitment_year) DO UPDATE SET
                    notification_status = excluded.notification_status,
                    official_notification_url = excluded.official_notification_url,
                    official_source_url = excluded.official_source_url,
                    source_checked_at = excluded.source_checked_at,
                    notification_date = excluded.notification_date,
                    application_start_date = excluded.application_start_date,
                    application_end_date = excluded.application_end_date,
                    prelims_date = excluded.prelims_date,
                    mains_date = excluded.mains_date,
                    interview_date = excluded.interview_date,
                    selection_process = excluded.selection_process,
                    eligibility = excluded.eligibility,
                    salary = excluded.salary,
                    notes = excluded.notes,
                    updated_at = excluded.updated_at
                """,
                (
                    body["id"], cycle.title, cycle.recruitment_year,
                    cycle.notification_status, cycle.official_notification_url,
                    cycle.official_source_url, cycle.source_checked_at or now,
                    cycle.notification_date, cycle.application_start_date,
                    cycle.application_end_date, cycle.prelims_date, cycle.mains_date,
                    cycle.interview_date, cycle.selection_process, cycle.eligibility,
                    cycle.salary, cycle.notes, now, now,
                ),
            )

    def list_cycles(self) -> list[sqlite3.Row]:
        """Return all cycles joined with their official recruiting body."""
        with self.connect() as connection:
            return connection.execute(
                """
                SELECT c.*, b.code AS body_code, b.name AS body_name,
                       b.official_website
                FROM recruitment_cycles AS c
                JOIN recruitment_bodies AS b ON b.id = c.recruitment_body_id
                ORDER BY b.code, c.recruitment_year DESC, c.title
                """
            ).fetchall()

    def add_milestone(self, milestone: RecruitmentMilestoneInput) -> None:
        """Store a dated milestone only when backed by an official source URL."""
        if milestone.date_confidence not in VALID_DATE_CONFIDENCES:
            raise ValueError("Unsupported date confidence")
        starts_on = self._validate_iso_date(milestone.starts_on, "starts_on")
        if milestone.ends_on:
            ends_on = self._validate_iso_date(milestone.ends_on, "ends_on")
            if ends_on < starts_on:
                raise ValueError("ends_on cannot precede starts_on")
        with self.connect() as connection:
            row = connection.execute(
                """
                SELECT c.id AS cycle_id, b.official_domains_json
                FROM recruitment_cycles AS c
                JOIN recruitment_bodies AS b ON b.id = c.recruitment_body_id
                WHERE b.code = ? AND c.title = ? AND c.recruitment_year IS ?
                """,
                (milestone.body_code, milestone.cycle_title, milestone.recruitment_year),
            ).fetchone()
            if row is None:
                raise ValueError("Milestone refers to an unknown recruitment cycle")
            self._validate_official_url(
                milestone.official_source_url,
                tuple(json.loads(row["official_domains_json"])),
            )
            now = utc_now()
            connection.execute(
                """
                INSERT INTO recruitment_milestones (
                    recruitment_cycle_id, code, label, starts_on, ends_on,
                    date_confidence, official_source_url, source_checked_at,
                    description, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(recruitment_cycle_id, code) DO UPDATE SET
                    label = excluded.label, starts_on = excluded.starts_on,
                    ends_on = excluded.ends_on, date_confidence = excluded.date_confidence,
                    official_source_url = excluded.official_source_url,
                    source_checked_at = excluded.source_checked_at,
                    description = excluded.description, updated_at = excluded.updated_at
                """,
                (
                    row["cycle_id"], milestone.code, milestone.label,
                    milestone.starts_on, milestone.ends_on, milestone.date_confidence,
                    milestone.official_source_url, milestone.source_checked_at or now,
                    milestone.description, now, now,
                ),
            )

    def list_milestones(self) -> list[sqlite3.Row]:
        """Return dated official milestones with sufficient event metadata."""
        with self.connect() as connection:
            return connection.execute(
                """
                SELECT m.*, c.title AS cycle_title, c.recruitment_year,
                       c.official_notification_url, c.selection_process, c.eligibility,
                       c.salary, b.code AS body_code, b.name AS body_name,
                       b.official_website
                FROM recruitment_milestones AS m
                JOIN recruitment_cycles AS c ON c.id = m.recruitment_cycle_id
                JOIN recruitment_bodies AS b ON b.id = c.recruitment_body_id
                ORDER BY m.starts_on, b.code, c.title, m.code
                """
            ).fetchall()

    @staticmethod
    def _validate_official_url(url: str, trusted_domains: Sequence[str]) -> None:
        """Reject URLs not hosted by a registered official domain."""
        parsed = urlparse(url)
        hostname = parsed.hostname.lower() if parsed.hostname else ""
        if parsed.scheme != "https" or not any(
            hostname == domain or hostname.endswith(f".{domain}")
            for domain in trusted_domains
        ):
            raise ValueError("Recruitment sources must use a registered official HTTPS domain")

    @staticmethod
    def _validate_iso_date(value: str, field_name: str) -> date:
        """Ensure a persisted date is a complete ISO 8601 calendar date."""
        try:
            return date.fromisoformat(value)
        except ValueError as error:
            raise ValueError(f"{field_name} must be an ISO 8601 date") from error
