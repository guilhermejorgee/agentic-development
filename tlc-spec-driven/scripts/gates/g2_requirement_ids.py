"""G2 — Requirement IDs.

Every WHEN/THEN in spec.md must carry a Requirement ID (pattern: ABC-NN).
Every task in tasks.md must cite at least one existing Requirement ID.
IDs must be unique across the spec.
"""
from __future__ import annotations

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult
from ..lib.spec_parser import parse_spec, parse_tasks


def run(paths: SpecPaths, feature: str) -> GateResult:
    spec_path = paths.feature_spec(feature)
    if not spec_path.exists():
        return GateResult.failed(
            "G2",
            f"spec.md not found: {spec_path}",
            exit_code=EXIT_MISSING,
        )

    spec = parse_spec(spec_path)
    violations: list[str] = list(spec.warnings)

    if not spec.requirements:
        violations.append("no WHEN/THEN/SHALL requirements detected in spec.md")

    seen: dict[str, int] = {}
    for r in spec.requirements:
        seen[r.req_id] = seen.get(r.req_id, 0) + 1
    for rid, count in seen.items():
        if count > 1:
            violations.append(f"duplicate Requirement ID: {rid} (appears {count}x)")

    tasks_path = paths.feature_tasks(feature)
    if tasks_path.exists():
        tasks, task_warnings = parse_tasks(tasks_path)
        violations.extend(task_warnings)
        for t in tasks:
            unknown = [rid for rid in t["req_ids"] if rid not in spec.req_ids]
            if unknown:
                violations.append(
                    f"Task {t['id']} cites unknown Req IDs: {unknown}"
                )

    if violations:
        return GateResult.failed(
            "G2",
            "requirement ID coverage incomplete",
            violations=violations,
            hints=[
                "format every WHEN/THEN as '1. WHEN ... THEN system SHALL ...' with an ID like AUTH-01 on the story heading or inline",
                "every task must cite at least one existing Requirement ID",
            ],
        )
    return GateResult.passed(
        "G2",
        f"{len(spec.requirements)} requirements, all IDs unique",
        requirements=len(spec.requirements),
    )
