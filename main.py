from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from config import PipelineConfig


Record = dict[str, Any]


def fetch_json(config: PipelineConfig) -> Any:
    headers = {"Accept": "application/json"}
    if config.api_token:
        headers["Authorization"] = f"Bearer {config.api_token}"

    request = Request(config.api_url, headers=headers)

    try:
        with urlopen(request, timeout=config.timeout_seconds) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            return json.loads(response.read().decode(charset))
    except HTTPError as exc:
        raise RuntimeError(f"API request failed with HTTP {exc.code}") from exc
    except URLError as exc:
        raise RuntimeError(f"API request failed: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("API response is not valid JSON") from exc


def extract_records(payload: Any) -> list[Record]:
    if isinstance(payload, list):
        records = payload
    elif isinstance(payload, dict):
        records = next(
            (
                payload[key]
                for key in ("data", "results", "items")
                if isinstance(payload.get(key), list)
            ),
            None,
        )
        if records is None:
            records = [payload]
    else:
        raise ValueError("API response must be a JSON object or array")

    if not all(isinstance(record, dict) for record in records):
        raise ValueError("API records must be JSON objects")

    return records


def write_records(records: list[Record], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.suffix.lower() == ".json":
        output_path.write_text(
            json.dumps(records, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return

    if output_path.suffix.lower() != ".csv":
        raise ValueError("OUTPUT_PATH must end in .csv or .json")

    fieldnames = sorted({field for record in records for field in record})
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def run(config: PipelineConfig) -> Path:
    payload = fetch_json(config)
    records = extract_records(payload)
    write_records(records, config.output_path)
    return config.output_path


def main() -> int:
    try:
        output_path = run(PipelineConfig.from_env(os.environ))
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
