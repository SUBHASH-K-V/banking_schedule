# Banking Aspirant OS 1.0.0

Released: 2026-07-13

## Highlights

- Official-source recruitment database for 19 target recruiting bodies.
- Confirmed and official-tentative date handling, with no speculative dates.
- RFC 5545 recruitment, study, current-affairs, mock-test, career, personal,
  finance, health, per-body, and master calendars.
- Two-year study, mock, current-affairs, and certification planning.
- JAIIB, CAIIB, NISM, and NCFM tracking with schedule checks marked Awaiting
  Official Notification when no dated official notice is available.
- Bootstrap dashboard, analytics, and explainable adaptive study planning.
- Local automation, calendar validation/merge, yearly release manifests, Docker,
  and GitHub Actions for tests, calendar validation, image builds, and scheduled
  source-monitor review artifacts.

## Data integrity

BAOS records a recruitment date only when it has a linked notification URL on a
registered official domain. Officially tentative dates remain visible as
tentative; source changes are reviewed rather than automatically converted to
dates.

## Upgrade notes

The 1.0.0 SQLite schema is initialized automatically by BAOS. Existing local
databases are upgraded by additive `CREATE TABLE IF NOT EXISTS` migrations and
retain user-owned planned events, profiles, and certification progress.
