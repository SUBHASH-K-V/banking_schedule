# Contributing to BAOS

Thank you for improving BAOS. Contributions should make preparation more useful
without weakening the project’s data-integrity guarantees.

## Development workflow

1. Create a focused branch from the current default branch.
2. Install dependencies as described in [INSTALL.md](INSTALL.md).
3. Make a narrowly scoped change with type hints, docstrings, logging where
   operationally useful, and tests.
4. Run `pytest`, `ruff check .`, and the relevant calendar validation command.
5. Submit a pull request that explains the user impact and test evidence.

## Recruitment-data contributions

Recruitment information has a higher evidence bar than ordinary code changes.

- Use only a first-party recruitment-body website or official notification.
- Include the exact official URL for every recorded date.
- Preserve the body’s terminology: use `official_tentative` if the official
  notice calls a date tentative.
- Do not derive an exact date from a month, an old pattern, a coaching site, a
  social post, or a search-result snippet alone.
- If no dated official notice exists, retain **Awaiting Official Notification**.
- Update `data/official_recruitment_cycles.json` and add a test covering the
  expected confidence classification.

See [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md) for the full policy.

## Calendar contributions

BAOS calendar artifacts must remain RFC 5545 compliant.

- Use stable UID keys, never random IDs for the same logical event.
- Use all-day dates only when no official event time is available.
- Use exclusive all-day `DTEND` values.
- Keep event descriptions useful and preserve source/provenance fields for
  recruitment events.
- Run `python scripts/validate_calendars.py` before submitting a release change.

## Code standards

- Python 3.11+ syntax, PEP 8 formatting, type annotations, and clear names.
- Keep framework-independent domain logic outside FastAPI route modules where
  practical so it can be tested without a web runtime.
- Preserve user-owned data when changing seed or automation behavior.
- Never commit local SQLite databases, generated calendars, environment files,
  or secrets.

## Reporting security issues

Do not file credentials, personal data, or exploitable security details in a
public issue. Contact the maintainers privately through the repository’s
security-advisory channel once configured.
