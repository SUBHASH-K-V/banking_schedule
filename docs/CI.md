# Continuous integration and official-source monitoring

BAOS uses GitHub Actions to protect source quality and calendar integrity.

## CI workflow

`.github/workflows/ci.yml` runs on pull requests, pushes to `main`, and manual
dispatch. It performs:

1. Tests and Ruff linting on Python 3.11 and 3.12.
2. Deterministic plan generation with a fixed start date.
3. RFC 5545 validation of generated calendars.
4. A Docker image build without publishing it.

The release workflow is intentionally maintainer-controlled: use
`python scripts/create_versioned_release.py` after all checks pass, then publish
the resulting `releases/v<version>` directory through the GitHub release UI or a
future signed-release workflow.

## Official source monitor

`.github/workflows/official-source-monitor.yml` runs every Monday at 03:17 UTC
and can be manually dispatched. It checks only URLs from the approved
official-source registry and uploads a JSON report as a 14-day workflow artifact.

The monitor has read-only repository permissions. It does not commit data, open
pull requests, or publish a date. Maintainers must review any changed or failed
source before updating reviewed data files.
