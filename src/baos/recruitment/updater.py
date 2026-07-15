"""Safe automated monitoring of official recruitment sources."""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass
from typing import BinaryIO
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from baos.recruitment.database import RecruitmentDatabase

LOGGER = logging.getLogger("baos.recruitment.updater")
USER_AGENT = "BAOS-Official-Source-Monitor/0.1"


@dataclass(frozen=True, slots=True)
class SourceCheckResult:
    """Outcome from checking one official source URL."""

    url: str
    status: int | None
    changed: bool | None
    error: str | None


def check_official_sources(
    database: RecruitmentDatabase, timeout_seconds: float = 20.0
) -> list[SourceCheckResult]:
    """Fetch approved official sources and record content changes.

    A changed source is deliberately not parsed into dates automatically. It is
    a review signal, preventing heuristic extraction from misclassifying dates.
    """
    results: list[SourceCheckResult] = []
    for source in database.list_official_sources():
        try:
            digest, status = _fetch_sha256(source["url"], timeout_seconds)
            changed = (
                source["last_content_sha256"] is not None
                and source["last_content_sha256"] != digest
            )
            database.record_source_check(
                source["id"], http_status=status, content_sha256=digest, error=None
            )
            results.append(SourceCheckResult(source["url"], status, changed, None))
            LOGGER.info("Checked official source %s (changed=%s)", source["url"], changed)
        except (HTTPError, URLError, OSError, TimeoutError) as error:
            message = str(error)
            database.record_source_check(
                source["id"], http_status=None, content_sha256=None, error=message
            )
            results.append(SourceCheckResult(source["url"], None, None, message))
            LOGGER.warning("Could not check official source %s: %s", source["url"], message)
    return results


def _fetch_sha256(url: str, timeout_seconds: float) -> tuple[str, int]:
    """Retrieve an official source and return its SHA-256 fingerprint and status."""
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout_seconds) as response:  # noqa: S310
        return _digest_stream(response), response.status


def _digest_stream(stream: BinaryIO) -> str:
    """Hash a stream incrementally so official PDFs are not held in memory."""
    digest = hashlib.sha256()
    while chunk := stream.read(64 * 1024):
        digest.update(chunk)
    return digest.hexdigest()
