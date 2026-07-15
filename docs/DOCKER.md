# Docker deployment

BAOS ships as a non-root Python 3.12 container. Its runtime database and
generated calendars live in `/var/lib/baos`, exposed as a Docker volume so
restarts and image upgrades preserve user-owned plans.

## Start with Compose

```bash
docker compose up --build -d
docker compose ps
```

Open `http://127.0.0.1:8000/`. Docker health checks query `/health` every 30
seconds after a short startup grace period.

## Runtime behavior

The entrypoint runs the same safe automation used locally before starting
Uvicorn:

1. Initialise the SQLite schema in the persistent volume.
2. Re-seed only reviewed local recruitment and certification reference data.
3. Preserve user-owned planned events and profiles.
4. Generate and validate all RFC 5545 calendars in the volume.

The container never performs network source checks by default. Run those only
when intentionally requested:

```bash
docker compose exec baos python scripts/run_automation.py \
  --database-path /var/lib/baos/baos.db \
  --calendar-dir /var/lib/baos/calendars \
  --check-live
```

## Useful commands

```bash
docker compose logs -f baos
docker compose exec baos python scripts/validate_calendars.py --calendar-dir /var/lib/baos/calendars
docker compose down
```

`docker compose down` keeps the named `baos-data` volume. To permanently remove
all local BAOS runtime data, use `docker compose down --volumes` only after
backing up the data you need.
