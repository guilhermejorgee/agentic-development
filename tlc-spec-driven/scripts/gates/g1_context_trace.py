"""G1 — Context-gathering proof.

Requires `.specs/features/<slug>/.trace/context.jsonl` with at least one entry
per artifact produced (spec, design, tasks). Each entry documents either a
sub-agent invocation OR an explicit read_file-based discovery with a
justification.

This enforces the "don't bloat main context / be deliberate" rule without
failing in environments without Explore.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult


REQUIRED_PHASES_BY_ARTIFACT = {
    "spec.md": "spec",
    "design.md": "design",
    "tasks.md": "tasks",
}

VALID_SOURCES = {"subagent", "read_file", "codenavi", "spec-researcher", "code-auditor"}


def run(paths: SpecPaths, feature: str) -> GateResult:
    fdir = paths.feature_dir(feature)
    if not fdir.exists():
        return GateResult.failed(
            "G1",
            f"feature directory missing: {fdir}",
            exit_code=EXIT_MISSING,
            hints=[f"run: tlc.py init feature {feature}"],
        )

    trace = paths.feature_trace(feature, "context.jsonl")
    if not trace.exists():
        return GateResult.failed(
            "G1",
            "context trace file missing",
            violations=[f"expected: {trace}"],
            exit_code=EXIT_MISSING,
            hints=[
                "record every context-gathering event before generating artifacts:",
                f"  tlc.py trace context --feature {feature} --phase spec "
                "--source subagent --query '...' --summary '...'",
            ],
        )

    entries: list[dict] = []
    bad_lines: list[str] = []
    for lineno, line in enumerate(trace.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError as exc:
            bad_lines.append(f"line {lineno}: {exc}")

    if bad_lines:
        return GateResult.failed(
            "G1", "context trace has malformed JSONL", violations=bad_lines
        )

    phases_with_context = {e.get("phase") for e in entries if e.get("source") in VALID_SOURCES}
    violations: list[str] = []
    for artifact, phase in REQUIRED_PHASES_BY_ARTIFACT.items():
        artifact_path = fdir / artifact
        if artifact_path.exists() and phase not in phases_with_context:
            violations.append(
                f"{artifact} exists but no context trace entry for phase '{phase}'"
            )

    # Each entry must have minimum fields.
    for i, e in enumerate(entries):
        for field in ("phase", "source", "summary"):
            if not e.get(field):
                violations.append(f"entry {i + 1} missing required field: {field}")
        if e.get("source") not in VALID_SOURCES:
            violations.append(
                f"entry {i + 1} invalid source: {e.get('source')!r} "
                f"(allowed: {sorted(VALID_SOURCES)})"
            )

    if violations:
        return GateResult.failed(
            "G1",
            "context-gathering proof incomplete",
            violations=violations,
            hints=[
                "every artifact (spec/design/tasks) needs at least one context trace",
                "preferred source: subagent (Explore). Fallback: read_file with justification",
            ],
        )

    return GateResult.passed(
        "G1",
        f"context trace valid ({len(entries)} entries, phases: {sorted(phases_with_context)})",
        entries=len(entries),
    )
