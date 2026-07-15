#!/bin/sh
set -eu

# Seed only reviewed local data, preserve existing user plans, regenerate
# RFC 5545 calendars, and validate them before accepting web traffic.
python scripts/run_automation.py \
  --database-path /var/lib/baos/baos.db \
  --calendar-dir /var/lib/baos/calendars

exec "$@"
