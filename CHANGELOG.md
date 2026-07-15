# Changelog

All notable changes to BAOS are documented here. The project follows the spirit
of [Keep a Changelog](https://keepachangelog.com/) and Semantic Versioning.

## [Unreleased]

### Planned

- Google Calendar integration and notification-provider support.

## [1.0.0] - 2026-07-13

### Added

- FastAPI application foundation, configuration, logging, CLI, test layout, and
  open-source repository structure.
- Normalized SQLite recruitment database for 19 target recruiting bodies.
- Official-source validation, date-confidence states, recruitment milestones,
  source monitoring registry, and safe refresh workflow.
- RFC 5545 calendar serializer, validator, per-body recruitment calendars,
  separate planning calendars, and merged master calendar.
- Officially sourced RBI, NABARD, and IBPS recruitment records; tentative dates
  remain explicitly tentative.
- Daily-to-two-year study, mock-test, current-affairs, and certification plans.
- JAIIB, CAIIB, NISM, and NCFM certification tracking.
- Bootstrap dashboard, analytics page/API, and explainable adaptive study-plan
  API/CLI.
- Calendar merge, validation, operational automation, and release-manifest
  commands.
- Docker and Compose deployment with persistent user data and health checks.
- GitHub Actions CI, Docker build verification, and scheduled official-source
  monitoring artifacts.

### Security and data integrity

- Recruitment dates require a matching official notification URL.
- Calendar and source automation never estimates missing recruitment dates.
