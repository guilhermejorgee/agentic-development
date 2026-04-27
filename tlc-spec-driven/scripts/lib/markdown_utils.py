"""Small markdown helpers shared across scaffold/gates."""
from __future__ import annotations

import re
from datetime import datetime, timezone


def iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_trailing_newline(text: str) -> str:
    return text if text.endswith("\n") else text + "\n"


SWEEP_MARKER_PATTERN = re.compile(
    r"<!--\s*sweep:\s*(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?Z?)"
    r"\s+context=(?P<ctx>task|feature|quick|spec)"
    r"\s+ref=(?P<ref>[^\s]+)"
    r"\s+sections=(?P<sections>[^\s]+)"
    r"\s+result=(?P<result>[^\s]+)"
    r"\s*-->"
)


def find_sweep_markers(text: str) -> list[dict]:
    out = []
    for m in SWEEP_MARKER_PATTERN.finditer(text):
        out.append(m.groupdict())
    return out
