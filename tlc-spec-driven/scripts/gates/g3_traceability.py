"""G3 — Traceability table completeness.

spec.md must contain a traceability table. Every Requirement ID parsed from
the spec must appear in the table with a valid status value. Optional flag
--all-green enforces that every row is ✅ Verified or ⚠️ Manual-Verify-Required
(used at feature-completion gate).
"""
from __future__ import annotations

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult
from ..lib.spec_parser import VALID_STATUSES, parse_spec


GREEN_STATUSES = {"✅ Verified", "Verified", "⚠️ Manual-Verify-Required", "Manual-Verify-Required"}


def run(paths: SpecPaths, feature: str, all_green: bool = False) -> GateResult:
    spec_path = paths.feature_spec(feature)
    if not spec_path.exists():
        return GateResult.failed(
            "G3", f"spec.md not found: {spec_path}", exit_code=EXIT_MISSING
        )

    spec = parse_spec(spec_path)
    violations: list[str] = []

    if not spec.trace_rows:
        violations.append("no traceability table found (expected markdown table with columns: ID | Description | Test | Status | Last Run)")

    missing = spec.req_ids - spec.traced_ids
    if missing:
        violations.append(f"requirements missing from traceability table: {sorted(missing)}")

    orphan = spec.traced_ids - spec.req_ids
    if orphan:
        violations.append(f"traceability rows referencing unknown IDs: {sorted(orphan)}")

    for row in spec.trace_rows:
        if not any(s in row.status for s in VALID_STATUSES):
            violations.append(
                f"{row.req_id} has invalid status: {row.status!r} "
                f"(valid: {sorted(VALID_STATUSES)})"
            )

    if all_green:
        reds = [
            r for r in spec.trace_rows
            if not any(g in r.status for g in GREEN_STATUSES)
        ]
        if reds:
            violations.append(
                "requirements not green: "
                + ", ".join(f"{r.req_id}={r.status!r}" for r in reds)
            )

    if violations:
        return GateResult.failed(
            "G3",
            "traceability incomplete" + (" (all-green check)" if all_green else ""),
            violations=violations,
            hints=[
                "keep a single table with one row per Requirement ID",
                "status must be one of: ✅ Verified | Failing | ❌ Blocked | ⚠️ Manual-Verify-Required | Pending",
            ],
        )
    return GateResult.passed(
        "G3",
        f"{len(spec.trace_rows)} trace rows cover {len(spec.req_ids)} requirements",
        rows=len(spec.trace_rows),
    )
