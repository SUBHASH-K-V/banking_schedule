"""Small, dependency-free RFC 5545 serializer for BAOS calendar artifacts."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5


@dataclass(frozen=True, slots=True)
class CalendarEvent:
    """A complete all-day BAOS event ready for RFC 5545 serialisation."""

    uid_key: str
    summary: str
    description: str
    url: str
    starts_on: date
    ends_on: date | None = None
    status: str = "CONFIRMED"
    categories: tuple[str, ...] = ("BAOS",)
    reminder_days: tuple[int, ...] = (7, 1)

    @property
    def uid(self) -> str:
        """Return a deterministic, globally unique identifier for this event."""
        return f"{uuid5(NAMESPACE_URL, self.uid_key)}@baos.opensource"

    @property
    def exclusive_end(self) -> date:
        """Return the RFC 5545 exclusive all-day end date."""
        return (self.ends_on or self.starts_on) + timedelta(days=1)


def build_calendar(name: str, events: list[CalendarEvent]) -> str:
    """Build an RFC 5545 VCALENDAR string with display alarms.

    All BAOS recruitment dates are all-day events, avoiding invented time zones
    or clock times. The caller must provide only complete, official calendar
    dates; month-only schedules stay in the database until a complete date is
    officially published.
    """
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "PRODID:-//Banking Aspirant OS//BAOS Calendar//EN",
        "VERSION:2.0",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{_escape_text(name)}",
    ]
    for event in events:
        if event.status not in {"CONFIRMED", "TENTATIVE"}:
            raise ValueError("Calendar event status must be CONFIRMED or TENTATIVE")
        lines.extend(
            (
                "BEGIN:VEVENT",
                f"UID:{event.uid}",
                f"DTSTAMP:{stamp}",
                f"DTSTART;VALUE=DATE:{event.starts_on.strftime('%Y%m%d')}",
                f"DTEND;VALUE=DATE:{event.exclusive_end.strftime('%Y%m%d')}",
                f"SUMMARY:{_escape_text(event.summary)}",
                f"DESCRIPTION:{_escape_text(event.description)}",
                f"URL:{event.url}",
                f"STATUS:{event.status}",
                f"CATEGORIES:{','.join(_escape_text(category) for category in event.categories)}",
            )
        )
        for days in event.reminder_days:
            if days < 0:
                raise ValueError("Reminder days must be zero or positive")
            lines.extend(
                (
                    "BEGIN:VALARM",
                    "ACTION:DISPLAY",
                    f"TRIGGER:-P{days}D",
                    f"DESCRIPTION:{_escape_text(event.summary)}",
                    "END:VALARM",
                )
            )
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold_line(line) for line in lines) + "\r\n"


def write_calendar(path: Path, name: str, events: list[CalendarEvent]) -> None:
    """Write a UTF-8 RFC 5545 calendar and validate it before it reaches users."""
    calendar_text = build_calendar(name, events)
    validate_calendar(calendar_text)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(calendar_text, encoding="utf-8", newline="")


def read_calendar_file(path: Path) -> str:
    """Read an ICS file without Python's universal-newline translation."""
    with path.open("r", encoding="utf-8", newline="") as file:
        return file.read()


def validate_calendar(calendar_text: str) -> None:
    """Validate BAOS's required RFC 5545 structural invariants.

    This complements standards-compliant calendar consumers by catching the
    common artifact errors before a release is produced.
    """
    if not calendar_text.endswith("\r\n"):
        raise ValueError("RFC 5545 output must end with CRLF")
    logical = _unfold_lines(calendar_text)
    required_calendar = {
        "BEGIN:VCALENDAR", "VERSION:2.0", "CALSCALE:GREGORIAN", "END:VCALENDAR"
    }
    if not required_calendar.issubset(logical):
        raise ValueError("Missing required VCALENDAR properties")
    event_count = logical.count("BEGIN:VEVENT")
    if event_count != logical.count("END:VEVENT"):
        raise ValueError("Unbalanced VEVENT blocks")
    for index, line in enumerate(logical):
        if line == "BEGIN:VEVENT":
            block: list[str] = []
            for candidate in logical[index + 1 :]:
                if candidate == "END:VEVENT":
                    break
                block.append(candidate)
            keys = {entry.split(":", 1)[0].split(";", 1)[0] for entry in block}
            required_event = {"UID", "DTSTAMP", "DTSTART", "DTEND", "SUMMARY", "DESCRIPTION"}
            if not required_event.issubset(keys):
                raise ValueError("VEVENT is missing a required property")


def _escape_text(value: str) -> str:
    """Escape RFC 5545 TEXT characters."""
    return value.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold_line(line: str) -> str:
    """Fold content lines at 75 octets using RFC 5545 continuation whitespace."""
    encoded = line.encode("utf-8")
    if len(encoded) <= 75:
        return line
    chunks: list[bytes] = []
    remaining = encoded
    first = True
    while remaining:
        limit = 75 if first else 74
        split_at = min(limit, len(remaining))
        while split_at and split_at < len(remaining) and (remaining[split_at] & 0xC0) == 0x80:
            split_at -= 1
        chunks.append(remaining[:split_at])
        remaining = remaining[split_at:]
        first = False
    return "\r\n ".join(chunk.decode("utf-8") for chunk in chunks)


def _unfold_lines(calendar_text: str) -> list[str]:
    """Unfold RFC 5545 content lines for validation."""
    lines = calendar_text.split("\r\n")
    unfolded: list[str] = []
    for line in lines:
        if line.startswith((" ", "\t")) and unfolded:
            unfolded[-1] += line[1:]
        elif line:
            unfolded.append(line)
    return unfolded
