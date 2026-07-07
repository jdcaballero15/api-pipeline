from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


@dataclass(frozen=True)
class PipelineConfig:
    api_url: str
    output_path: Path = Path("output/data.csv")
    timeout_seconds: int = 30
    api_token: str | None = None

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> "PipelineConfig":
        api_url = env.get("API_URL", "").strip()
        if not api_url:
            raise ValueError("API_URL is required")

        output_path = Path(env.get("OUTPUT_PATH", "output/data.csv"))
        timeout_raw = env.get("REQUEST_TIMEOUT", "30")

        try:
            timeout_seconds = int(timeout_raw)
        except ValueError as exc:
            raise ValueError("REQUEST_TIMEOUT must be an integer") from exc

        if timeout_seconds <= 0:
            raise ValueError("REQUEST_TIMEOUT must be greater than zero")

        api_token = env.get("API_TOKEN") or None

        return cls(
            api_url=api_url,
            output_path=output_path,
            timeout_seconds=timeout_seconds,
            api_token=api_token,
        )
