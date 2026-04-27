"""G12 — ROADMAP.md active status check.

Before a feature can be declared *specified* (phase-advance specify), all its
rows in ROADMAP.md must show an active or complete status — 🟢 Planned /
Pending is no longer acceptable once work has started.

Passes when:

  1. At least one line in ROADMAP.md references the slug.
  2. Every line containing the slug that carries a recognisable status marker
     shows In Progress or Complete — no Planned/Pending lines are tolerated.

This is the counterpart to G8 (checks complete at *end* of feature). G12
checks the roadmap is moved out of "not started" at the *beginning* of work
so the roadmap is kept current throughout the entire lifecycle, not just at
completion.
"""
from __future__ import annotations

import re

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult


# ── "already active or done" markers ──────────────────────────────────────────
ACTIVE_PATTERNS = [
    re.compile(r"In\s*Progress", re.IGNORECASE),
    re.compile(r"🟡"),
    re.compile(r"✅\s*(Complete|Done)", re.IGNORECASE),
    re.compile(r"\[x\]", re.IGNORECASE),
    re.compile(r"\bStatus:\s*(complete|in.progress)\b", re.IGNORECASE),
]

# ── "not yet started" markers ─────────────────────────────────────────────────
NOT_STARTED_PATTERNS = [
    re.compile(r"🟢\s*Planned", re.IGNORECASE),
    re.compile(r"\bPlanned\b", re.IGNORECASE),
    re.compile(r"\bPending\b", re.IGNORECASE),
]


def _has_active(line: str) -> bool:
    return any(p.search(line) for p in ACTIVE_PATTERNS)


def _has_not_started(line: str) -> bool:
    return any(p.search(line) for p in NOT_STARTED_PATTERNS)


def run(paths: SpecPaths, ref: str) -> GateResult:
    if not paths.roadmap_md.exists():
        return GateResult.failed(
            "G12",
            f"ROADMAP.md not found: {paths.roadmap_md}",
            exit_code=EXIT_MISSING,
            hints=["run: tlc.py init project"],
        )

    text = paths.roadmap_md.read_text(encoding="utf-8")
    matching = [ln for ln in text.splitlines() if ref in ln]

    if not matching:
        return GateResult.failed(
            "G12",
            f"ROADMAP.md does not mention '{ref}'",
            hints=[
                f"add '{ref}' to the relevant milestone table in ROADMAP.md, then:",
                f"  tlc.py roadmap update --ref {ref} --status in-progress",
            ],
        )

    not_started_lines = [ln for ln in matching if _has_not_started(ln)]
    active_lines = [ln for ln in matching if _has_active(ln)]

    if not_started_lines:
        return GateResult.failed(
            "G12",
            f"'{ref}' is still marked Planned/Pending in ROADMAP.md — update it to In Progress before specifying",
            violations=[
                "not-started entries (must be updated):",
                *[f"  {ln.strip()}" for ln in not_started_lines],
            ],
            hints=[
                f"run: tlc.py roadmap update --ref {ref} --status in-progress",
            ],
        )

    if not active_lines:
        return GateResult.failed(
            "G12",
            f"'{ref}' rows in ROADMAP.md carry no recognisable status — ensure a status cell is present",
            violations=[f"  {ln.strip()}" for ln in matching],
            hints=[f"run: tlc.py roadmap update --ref {ref} --status in-progress"],
        )

    return GateResult.passed(
        "G12",
        f"ROADMAP.md shows '{ref}' as active/in-progress in all {len(active_lines)} location(s)",
    )
