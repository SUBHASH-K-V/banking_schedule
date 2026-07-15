"""Centralised, idempotent logging setup."""

from __future__ import annotations

import logging


def configure_logging(level: str) -> None:
    """Configure the BAOS logger without mutating unrelated application loggers."""
    logger = logging.getLogger("baos")
    logger.setLevel(level)
    if logger.handlers:
        return

    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    )
    logger.addHandler(handler)
    logger.propagate = False
