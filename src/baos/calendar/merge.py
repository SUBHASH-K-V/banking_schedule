"""Safe merging of BAOS-compatible RFC 5545 calendar files."""

from __future__ import annotations

from pathlib import Path

from baos.calendar.ics import read_calendar_file, validate_calendar

HEADER = (
    "BEGIN:VCALENDAR",
    "PRODID:-//Banking Aspirant OS//BAOS Calendar//EN",
    "VERSION:2.0",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
)


def merge_calendars(name: str, paths: list[Path]) -> str:
    """Merge VEVENTs from valid calendars, retaining each UID only once."""
    seen_uids: set[str] = set()
    events: list[list[str]] = []
    for path in paths:
        content = read_calendar_file(path)
        validate_calendar(content)
        for event in _event_blocks(content):
            uid = _event_uid(event)
            if uid not in seen_uids:
                seen_uids.add(uid)
                events.append(event)
    lines = [*HEADER, f"X-WR-CALNAME:{name}"]
    for event in events:
        lines.extend(event)
    lines.append("END:VCALENDAR")
    merged = "\r\n".join(lines) + "\r\n"
    validate_calendar(merged)
    return merged


def write_merged_calendar(output_path: Path, name: str, paths: list[Path]) -> None:
    """Merge source calendars and write one validated master artifact."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(merge_calendars(name, paths), encoding="utf-8", newline="")


def _event_blocks(content: str) -> list[list[str]]:
    """Extract raw VEVENT blocks without modifying calendar property values."""
    blocks: list[list[str]] = []
    current: list[str] | None = None
    for line in content.split("\r\n"):
        if line == "BEGIN:VEVENT":
            if current is not None:
                raise ValueError("Nested VEVENT block is invalid")
            current = [line]
        elif line == "END:VEVENT":
            if current is None:
                raise ValueError("VEVENT end without start")
            current.append(line)
            blocks.append(current)
            current = None
        elif current is not None:
            current.append(line)
    if current is not None:
        raise ValueError("Unterminated VEVENT block")
    return blocks


def _event_uid(event: list[str]) -> str:
    """Return the stable UID from a VEVENT block."""
    for line in event:
        if line.startswith("UID:"):
            return line.removeprefix("UID:")
    raise ValueError("VEVENT does not contain a UID")
