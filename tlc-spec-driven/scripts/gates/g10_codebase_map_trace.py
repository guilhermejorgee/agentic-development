"""G10 — Codebase map exploration trace.

Requires `.specs/codebase/.trace/map.jsonl` with at least one entry per
required map file. Each entry must document an explicit discovery act
(subagent, codenavi, or read_file with justification).

The trail is how we prove the map was grounded in real exploration rather
than invented by the model.
"""
from __future__ import annotations

import json

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult
from .g9_codebase_map_complete import REQUIRED_FILES


VALID_SOURCES = {"subagent", "codenavi", "read_file", "spec-researcher", "code-auditor"}


def run(paths: SpecPaths) -> GateResult:
    cdir = paths.codebase_dir
    if not cdir.exists():
        return GateResult.failed(
            "G10",
            f"codebase map directory missing: {cdir}",
            exit_code=EXIT_MISSING,
            hints=["run: tlc.py init codebase"],
        )

    trace = paths.codebase_trace_file
    if not trace.exists():
        return GateResult.failed(
            "G10",
            "map exploration trace missing",
            violations=[f"expected: {trace}"],
            exit_code=EXIT_MISSING,
            hints=[
                "record every discovery before writing map files:",
                "  tlc.py trace map --file STACK.md --source subagent "
                "--query '...' --summary '...'",
            ],
        )

    entries: list[dict] = []
    bad: list[str] = []
    for lineno, line in enumerate(trace.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError as exc:
            bad.append(f"line {lineno}: {exc}")
    if bad:
        return GateResult.failed(
            "G10", "map trace has malformed JSONL", violations=bad
        )

    violations: list[str] = []
    files_with_entries = {
        e.get("file") for e in entries if e.get("source") in VALID_SOURCES
    }
    for name in REQUIRED_FILES:
        if name not in files_with_entries:
            violations.append(f"{name}: no valid trace entry")

    for i, e in enumerate(entries):
        for field in ("file", "source", "summary"):
            if not e.get(field):
                violations.append(f"entry {i + 1} missing required field: {field}")
        if e.get("source") not in VALID_SOURCES:
            violations.append(
                f"entry {i + 1} invalid source: {e.get('source')!r} "
                f"(allowed: {sorted(VALID_SOURCES)})"
            )

    if violations:
        return GateResult.failed(
            "G10",
            "map exploration trace incomplete",
            violations=violations,
            hints=[
                "for each map file, invoke an Explore subagent (or codenavi) and record via:",
                "  tlc.py trace map --file <name> --source subagent --summary '...'",
                "subagents can run in parallel — one per file category",
            ],
        )

    return GateResult.passed(
        "G10", f"map trace complete ({len(entries)} entries across {len(REQUIRED_FILES)} files)"
    )
