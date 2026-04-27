"""G5 — Tests were run and reconciled with traceability.

Checks that `.trace/tests.jsonl` has an entry recorded AFTER the most recent
spec.md modification for every non-manual requirement. This prevents the LLM
from editing the spec and marking it ✅ without re-running tests.

Entry schema (one JSON object per line):
    {"ts": "...", "req_id": "AUTH-01", "cmd": "...", "status": "pass|fail",
     "iter": 1, "task": "T3"}
"""
from __future__ import annotations

import json

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult
from ..lib.spec_parser import parse_spec


def run(
    paths: SpecPaths,
    feature: str,
    require_pass: bool = False,
    priority: str | None = None,
) -> GateResult:
    spec_path = paths.feature_spec(feature)
    if not spec_path.exists():
        return GateResult.failed("G5", f"spec.md not found: {spec_path}", exit_code=EXIT_MISSING)

    trace = paths.feature_trace(feature, "tests.jsonl")
    if not trace.exists():
        return GateResult.failed(
            "G5",
            "test run trace missing",
            violations=[f"expected: {trace}"],
            exit_code=EXIT_MISSING,
            hints=[
                "after each test run, record outcome:",
                f"  tlc.py trace test-run --feature {feature} --req AUTH-01 --task T3 "
                "--cmd 'pytest tests/...' --status pass --iter 1",
            ],
        )

    spec_mtime = spec_path.stat().st_mtime
    entries: list[dict] = []
    for line in trace.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError as exc:
            return GateResult.failed("G5", f"malformed tests.jsonl: {exc}")

    # Take latest entry per req_id.
    latest: dict[str, dict] = {}
    for e in entries:
        rid = e.get("req_id")
        if not rid:
            continue
        prev = latest.get(rid)
        if prev is None or e.get("ts", "") >= prev.get("ts", ""):
            latest[rid] = e

    spec = parse_spec(spec_path)
    target = spec.requirements
    if priority:
        target = [r for r in spec.requirements if (r.priority or "").upper() == priority.upper()]
        if not target:
            return GateResult.failed("G5", f"no requirements matched priority {priority}")

    violations: list[str] = []
    trace_mtime = trace.stat().st_mtime
    for r in target:
        # Skip manual rows.
        row = next((t for t in spec.trace_rows if t.req_id == r.req_id), None)
        if row and "Manual-Verify-Required" in row.status:
            continue
        e = latest.get(r.req_id)
        if e is None:
            violations.append(f"{r.req_id}: no test-run trace entry")
            continue
        if trace_mtime < spec_mtime:
            violations.append(
                f"{r.req_id}: spec.md modified after last test-run entry — re-run tests"
            )
        if require_pass and e.get("status") != "pass":
            violations.append(
                f"{r.req_id}: last test run status={e.get('status')!r} (expected pass)"
            )

    if violations:
        return GateResult.failed(
            "G5",
            "test execution proof incomplete",
            violations=violations,
            hints=[
                "execute the runner: tlc.py run-tests --feature <f> --req <ID>",
                "this records the outcome and keeps spec traceability consistent",
            ],
        )
    return GateResult.passed("G5", f"test runs recorded for {len(target)} requirements")
