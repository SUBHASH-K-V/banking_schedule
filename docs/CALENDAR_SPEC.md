# BAOS calendar format

BAOS emits UTF-8 RFC 5545-compatible `.ics` files for every calendar category,
each recruitment body, and the merged master calendar.

## Event guarantees

- `VCALENDAR` includes `PRODID`, `VERSION:2.0`, `CALSCALE:GREGORIAN`, and
  `METHOD:PUBLISH`.
- Every `VEVENT` has a deterministic UID, UTC `DTSTAMP`, `DTSTART`, exclusive
  `DTEND`, summary, description, URL, status, categories, and display alarms.
- Event text is escaped and content lines are folded at RFC 5545-compatible
  octet lengths.
- Files use CRLF line endings and end with CRLF.
- All-day dates use `VALUE=DATE`; BAOS never invents a time of day.

## Recruitment descriptions

Recruitment events include the recruiting body, official website, notification
link, official source, selection process, eligibility, salary when present,
source-check timestamp, and confirmed/tentative classification.

## Validation and merge

Run:

```bash
python scripts/validate_calendars.py
python scripts/merge_calendars.py
```

The merge command validates inputs and deduplicates events by UID. The release
command validates again before copying artifacts and produces SHA-256 hashes.
