"""Export official-source monitoring state as a portable JSON report."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from baos.recruitment.database import RecruitmentDatabase  # noqa: E402


def main() -> None:
    """Write a JSON report suitable for CI artifacts and maintainer review."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database-path", type=Path, default=PROJECT_ROOT / "data" / "baos.db")
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    database = RecruitmentDatabase(arguments.database_path)
    sources = database.list_official_sources()
    report = {
        "generated_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
        "source_count": len(sources),
        "sources": [
            {
                "body_code": source["body_code"],
                "label": source["label"],
                "url": source["url"],
                "source_type": source["source_type"],
                "last_checked_at": source["last_checked_at"],
                "last_http_status": source["last_http_status"],
                "last_successful_at": source["last_successful_at"],
                "last_error": source["last_error"],
                "content_sha256": source["last_content_sha256"],
            }
            for source in sources
        ],
    }
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote official-source report for {len(sources)} sources to {arguments.output}.")


if __name__ == "__main__":
    main()
