# Install and operate BAOS

## Requirements

- Python 3.11 or newer
- `pip`
- Internet access only when running an optional `--check-live` source check

## Local development installation

```bash
git clone https://github.com/baos-community/banking-aspirant-os.git
cd banking-aspirant-os
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS/Linux
source .venv/bin/activate
```

Install the application and development tools:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Configure

Copy `.env.example` to `.env` and adjust only the values needed locally.

```text
BAOS_ENVIRONMENT=development
BAOS_LOG_LEVEL=INFO
BAOS_DATABASE_URL=sqlite:///data/baos.db
```

BAOS currently supports SQLite URLs of the form `sqlite:///relative/or/absolute.db`.

## Initialise data and calendars

```bash
python scripts/init_recruitment_database.py
python scripts/generate_study_plan.py --start-date 2026-07-13
python scripts/generate_mock_plan.py --start-date 2026-07-13
python scripts/generate_current_affairs_plan.py --start-date 2026-07-13
python scripts/generate_certification_plan.py --start-date 2026-07-13
python scripts/validate_calendars.py
python scripts/create_versioned_release.py
```

For ordinary operations, use the idempotent combined command instead:

```bash
python scripts/run_automation.py
```

It re-seeds reviewed official data, preserves user-owned planned events, and
regenerates all calendar artifacts. Add `--check-live` only when network access
is available; it checks the approved official-source registry and records
content health without auto-importing dates.

## Run the application

```bash
uvicorn baos.main:app --reload
```

Useful endpoints:

- `/` — operational dashboard
- `/analytics` — planning and source-health analytics
- `/api/dashboard` — dashboard JSON
- `/api/analytics` — analytics JSON
- `/docs` — OpenAPI documentation
- `/health` — liveness endpoint

## Test and quality checks

```bash
pytest
ruff check .
python scripts/validate_calendars.py
```

## Adaptive plan example

```bash
python scripts/generate_adaptive_plan.py --name "Aspirant" --exam-focus "Bank PO" \
  --daily-minutes 180 --days-until-exam 90 --score "Reasoning=42" \
  --score "Quantitative Aptitude=58" --apply
```

The `--apply` option creates a seven-day adaptive overlay in the study calendar.
It is based only on the supplied profile; `days_until_exam` is user input, not a
recruitment date asserted by BAOS.

## Docker

For container deployment, run `docker compose up --build -d`. The image uses a
non-root account and stores the SQLite database and generated calendars in a
persistent named volume. See [docs/DOCKER.md](docs/DOCKER.md) for operations.
