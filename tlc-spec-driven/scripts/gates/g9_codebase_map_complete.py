"""G9 — Codebase map completeness.

Validates that `.specs/codebase/` contains all 7 expected map files, each with:
  - a non-TBD `**Analyzed:** <value>` header
  - no remaining `[TODO-MAP]` placeholders
  - body size above the stub template threshold

Runs only when `.specs/codebase/` exists (brownfield map is opt-in). Missing
directory yields EXIT_MISSING so the phase-advance suite surfaces it clearly.
"""
from __future__ import annotations

import re
from pathlib import Path

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult


REQUIRED_FILES = [
    "STACK.md",
    "ARCHITECTURE.md",
    "CONVENTIONS.md",
    "STRUCTURE.md",
    "TESTING.md",
    "INTEGRATIONS.md",
    "CONCERNS.md",
]

ANALYZED_RE = re.compile(r"\*\*Analyzed:\*\*\s*(.+?)\s*$", re.MULTILINE)
MIN_BODY_BYTES = 400  # every stub is >200B; real content always exceeds this.


def run(paths: SpecPaths) -> GateResult:
    cdir = paths.codebase_dir
    if not cdir.exists():
        return GateResult.failed(
            "G9",
            f"codebase map directory missing: {cdir}",
            exit_code=EXIT_MISSING,
            hints=["run: tlc.py init codebase"],
        )

    violations: list[str] = []
    for name in REQUIRED_FILES:
        target = paths.codebase_file(name)
        if not target.exists():
            violations.append(f"{name}: missing")
            continue
        text = target.read_text(encoding="utf-8")
        if len(text.encode("utf-8")) < MIN_BODY_BYTES:
            violations.append(f"{name}: body too small (stub not filled)")
        if "[TODO-MAP]" in text:
            violations.append(f"{name}: unresolved [TODO-MAP] placeholder")
        m = ANALYZED_RE.search(text)
        if not m:
            violations.append(f"{name}: missing '**Analyzed:** <date>' header")
        else:
            value = m.group(1).strip()
            if value.lower() in {"_tbd_", "tbd", "", "[date]"}:
                violations.append(f"{name}: 'Analyzed' still {value!r}")

    if violations:
        return GateResult.failed(
            "G9",
            "codebase map incomplete",
            violations=violations,
            hints=[
                "fill every stub with real observations (reference actual files)",
                "update `**Analyzed:** <ISO date>` header on each file",
                "remove all `[TODO-MAP]` markers",
            ],
        )

    return GateResult.passed(
        "G9",
        f"codebase map complete ({len(REQUIRED_FILES)} files, all stubs filled)",
    )
