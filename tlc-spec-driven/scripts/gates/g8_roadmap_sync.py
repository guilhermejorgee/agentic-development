"""G8 — ROADMAP.md sync.

Every feature and quick task closed must flip ALL its status cells in
ROADMAP.md to complete. G8 passes only when:

  1. At least one line references the slug.
  2. Every line containing the slug that also carries a recognisable status
     marker shows a *complete* marker — no incomplete marker is tolerated
     alongside a complete one (false-positive guard).

This prevents the failure mode where `roadmap update` updated an appended
tracking row but left the milestone narrative section still showing
🟢 Planned / Pending / In Progress.
"""
from __future__ import annotations

import re

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult


COMPLETE_PATTERNS = [
    re.compile(r"✅\s*(Complete|Done)", re.IGNORECASE),
    re.compile(r"\[x\]", re.IGNORECASE),
    re.compile(r"\bStatus:\s*complete\b", re.IGNORECASE),
]

INCOMPLETE_PATTERNS = [
    re.compile(r"🟢\s*Planned", re.IGNORECASE),
    re.compile(r"🟡\s*In\s*Progress", re.IGNORECASE),
    re.compile(r"🔴\s*Blocked", re.IGNORECASE),
    re.compile(r"⏸\s*Paused", re.IGNORECASE),
    re.compile(r"\bPending\b", re.IGNORECASE),
    re.compile(r"\bIn\s*Progress\b", re.IGNORECASE),
    re.compile(r"\bPlanned\b", re.IGNORECASE),
    re.compile(r"\bBlocked\b", re.IGNORECASE),
]


def _has_complete(line: str) -> bool:
    return any(p.search(line) for p in COMPLETE_PATTERNS)


def _has_incomplete(line: str) -> bool:
    return any(p.search(line) for p in INCOMPLETE_PATTERNS)


def run(paths: SpecPaths, ref: str) -> GateResult:
    if not paths.roadmap_md.exists():
        return GateResult.failed(
            "G8",
            f"ROADMAP.md not found: {paths.roadmap_md}",
            exit_code=EXIT_MISSING,
        )

    text = paths.roadmap_md.read_text(encoding="utf-8")
    matching = [ln for ln in text.splitlines() if ref in ln]

    if not matching:
        return GateResult.failed(
            "G8",
            f"ROADMAP.md does not mention '{ref}'",
            hints=[
                f"add '{ref}' to the relevant milestone table in ROADMAP.md, then:",
                f"  tlc.py roadmap update --ref {ref} --status complete",
            ],
        )

    complete_lines = [ln for ln in matching if _has_complete(ln)]
    incomplete_lines = [ln for ln in matching if _has_incomplete(ln)]

    if not complete_lines:
        return GateResult.failed(
            "G8",
            f"'{ref}' exists in ROADMAP.md but is not marked complete",
            violations=[f"  {ln.strip()}" for ln in matching],
            hints=[f"run: tlc.py roadmap update --ref {ref} --status complete"],
        )

    if incomplete_lines:
        return GateResult.failed(
            "G8",
            f"'{ref}' is marked complete in one place but still shows incomplete status elsewhere — contradictory roadmap",
            violations=[
                "incomplete entries (must also be updated to ✅ Complete):",
                *[f"  {ln.strip()}" for ln in incomplete_lines],
            ],
            hints=[
                "run: tlc.py roadmap update --ref {r} --status complete".format(r=ref),
                "if the milestone narrative section still shows 🟢 Planned,",
                "ensure the feature appears in a | ref | ... | table row there too",
            ],
        )

    return GateResult.passed(
        "G8",
        f"ROADMAP.md shows '{ref}' complete in all {len(complete_lines)} location(s)",
    )
