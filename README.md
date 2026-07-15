# Banking Aspirant OS (BAOS)

BAOS is an open-source recruitment, calendar, and preparation-management system
for India’s banking and financial-sector aspirants. It combines verified
recruitment data, RFC 5545 calendars, study planning, mock planning, current
affairs, certification tracking, an adaptive planner, a dashboard, and
automation.

## Status

Current release: **1.0.0**. The core official-data, planning, calendar,
dashboard, analytics, adaptive-planning, automation, Docker, and CI workflows
are implemented.

## Core guarantees

- Recruitment dates are accepted only with an official notification URL from a
  registered official domain.
- An official date labelled tentative remains `STATUS:TENTATIVE` in ICS and
  `TENTATIVE -` in the event title.
- Unknown recruitment and certification schedules are represented as **Awaiting
  Official Notification**—never estimated.
- Generated calendars use RFC 5545 conventions: CRLF line endings, stable UIDs,
  `DTSTART`/exclusive `DTEND`, alarms, escaping, and validation.
- Automated source monitoring detects changes but never uses heuristic date
  extraction to introduce unverified data.

## Features

- Recruitment source registry for IBPS, SBI, RBI, NABARD, SIDBI, SEBI, EPFO,
  PFRDA, IFSCA, IRDAI, LIC, NIACL, UIIC, OICL, GIC, AIC, EXIM Bank, NHB, and IFCI.
- Separate recruitment, study, current-affairs, mock-test, career, personal,
  finance, and health calendars, plus a merged master calendar and a calendar
  per recruiting body.
- Daily-to-two-year study planner, mock-test planner, current-affairs planner,
  and certification tracker for JAIIB, CAIIB, NISM, and NCFM.
- Bootstrap dashboard, read-only analytics endpoints, and an explainable
  adaptive planner based only on user-provided profile data.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python scripts/run_automation.py
uvicorn baos.main:app --reload
```

Open `http://127.0.0.1:8000/` for the dashboard. Read [INSTALL.md](INSTALL.md)
for complete setup and operational commands.

## Common commands

```bash
# Refresh reviewed official data and regenerate/validate calendar artifacts.
python scripts/run_automation.py

# Optionally check registered official sources over the network.
python scripts/run_automation.py --check-live

# Generate plans (all examples use an explicit start date for reproducibility).
python scripts/generate_study_plan.py --start-date 2026-07-13
python scripts/generate_mock_plan.py --start-date 2026-07-13
python scripts/generate_current_affairs_plan.py --start-date 2026-07-13
python scripts/generate_certification_plan.py --start-date 2026-07-13

# Validate, merge, and package calendars.
python scripts/validate_calendars.py
python scripts/merge_calendars.py
python scripts/create_yearly_release.py --year 2026
```

## Project layout

```text
assets/       Static project assets
calendars/    Generated RFC 5545 calendars (not committed)
data/         Reviewed source seeds and local SQLite database
docs/         Data governance and calendar format notes
releases/     Generated yearly releases (not committed)
scripts/      Reproducible operational commands
src/baos/     Application, data, planner, analytics, and calendar code
tests/        Automated tests
```

## Documentation

- [Installation and operations](INSTALL.md)
- [Contributing](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)
- [Roadmap](ROADMAP.md)
- [Official data governance](docs/DATA_GOVERNANCE.md)
- [Calendar format and validation](docs/CALENDAR_SPEC.md)
- [Docker deployment](docs/DOCKER.md)
- [Continuous integration and source monitoring](docs/CI.md)

## License

BAOS is released under the [MIT License](LICENSE).
