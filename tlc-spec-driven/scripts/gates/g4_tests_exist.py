"""G4 — Test files exist before implementation.

For each requirement mapped to a task (or explicitly passed via --req), the
traceability table's "Test" column must reference at least one file path
that exists in the project root. A row marked ⚠️ Manual-Verify-Required is
exempt. Tests may be red at this point — G4 only ensures they exist.
"""
from __future__ import annotations

import re
from pathlib import Path

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult
from ..lib.spec_parser import parse_spec


# Matches tokens that look like file paths (heuristic): contain / or .
PATH_TOKEN = re.compile(r"[A-Za-z0-9_./\\-]+\.[A-Za-z0-9]+")


def run(paths: SpecPaths, feature: str, req_ids: list[str] | None = None) -> GateResult:
    spec_path = paths.feature_spec(feature)
    if not spec_path.exists():
        return GateResult.failed("G4", f"spec.md not found: {spec_path}", exit_code=EXIT_MISSING)

    spec = parse_spec(spec_path)
    target_rows = spec.trace_rows
    if req_ids:
        target_rows = [r for r in spec.trace_rows if r.req_id in set(req_ids)]
        missing = set(req_ids) - {r.req_id for r in target_rows}
        if missing:
            return GateResult.failed(
                "G4",
                f"requested Req IDs not in traceability table: {sorted(missing)}",
                exit_code=EXIT_MISSING,
            )

    violations: list[str] = []
    for row in target_rows:
        if "Manual-Verify-Required" in row.status:
            continue
        tokens = PATH_TOKEN.findall(row.test)
        if not tokens:
            violations.append(
                f"{row.req_id}: Test column has no file-path token (got {row.test!r})"
            )
            continue
        existing = [t for t in tokens if (paths.root / t).exists()]
        if not existing:
            violations.append(
                f"{row.req_id}: no test file exists (looked for: {tokens})"
            )

    if violations:
        return GateResult.failed(
            "G4",
            "test files missing before implementation",
            violations=violations,
            hints=[
                "write the failing test first — the file must exist even if it's red",
                "reference it in the Test column as a real repo-relative path",
                "if a requirement truly cannot be automated, change its status to ⚠️ Manual-Verify-Required with justification",
            ],
        )
    return GateResult.passed("G4", f"test files present for {len(target_rows)} rows")
