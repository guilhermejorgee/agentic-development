"""G11 — Pre-implementation context trace.

Before writing code for a task, the agent must record an explicit
context-gathering entry in `context.jsonl` with phase='implement' and
task=<Tn>. This proves the implementation was preceded by deliberate
exploration (reading spec, design, files to touch) rather than coding
from memory or imagination.

Gate scope: per-task.  Called inside `phase-advance task` with --ref <Tn>.
"""
from __future__ import annotations

import json

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult


VALID_SOURCES = {"subagent", "read_file", "codenavi", "spec-researcher", "code-auditor"}


def run(paths: SpecPaths, feature: str, task_ref: str) -> GateResult:
    """Return passed iff context.jsonl has ≥1 implement-phase entry for task_ref."""
    fdir = paths.feature_dir(feature)
    if not fdir.exists():
        return GateResult.failed(
            "G11",
            f"feature directory missing: {fdir}",
            exit_code=EXIT_MISSING,
            hints=[f"run: tlc.py init feature {feature}"],
        )

    trace = paths.feature_trace(feature, "context.jsonl")
    if not trace.exists():
        return GateResult.failed(
            "G11",
            "context trace file missing",
            violations=[f"expected: {trace}"],
            exit_code=EXIT_MISSING,
            hints=[
                f"record pre-implementation context before coding {task_ref}:",
                f"  tlc.py trace context --feature {feature} --phase implement "
                f"--task {task_ref} --source subagent "
                "--query 'read spec+design+files to touch' --summary '...'",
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
        return GateResult.failed("G11", "context trace has malformed JSONL", violations=bad)

    impl_entries = [
        e for e in entries
        if e.get("phase") == "implement"
        and e.get("task") == task_ref
        and e.get("source") in VALID_SOURCES
    ]

    if not impl_entries:
        return GateResult.failed(
            "G11",
            f"no pre-implementation context trace for task {task_ref!r}",
            violations=[
                f"context.jsonl has no entry with phase='implement' and task='{task_ref}'"
            ],
            hints=[
                f"before writing any code for {task_ref}, run an Explore subagent to read",
                "  spec.md, design.md, files to touch, and existing patterns, then record:",
                f"  tlc.py trace context --feature {feature} --phase implement "
                f"--task {task_ref} --source subagent --summary '<what you found>'",
            ],
        )

    # Validate each entry has minimum required fields.
    violations: list[str] = []
    for i, e in enumerate(impl_entries):
        for field in ("task", "source", "summary"):
            if not e.get(field):
                violations.append(
                    f"implement entry {i + 1} for {task_ref}: missing field '{field}'"
                )
        if e.get("source") not in VALID_SOURCES:
            violations.append(
                f"implement entry {i + 1} for {task_ref}: invalid source "
                f"{e.get('source')!r} (allowed: {sorted(VALID_SOURCES)})"
            )
    if violations:
        return GateResult.failed(
            "G11",
            "pre-implementation trace entry is malformed",
            violations=violations,
        )

    return GateResult.passed(
        "G11",
        f"pre-implementation context recorded for {task_ref} "
        f"({len(impl_entries)} entr{'y' if len(impl_entries) == 1 else 'ies'})",
    )
