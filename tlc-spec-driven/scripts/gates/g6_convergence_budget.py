"""G6 — Convergence loop budget.

The Ralph loop allows max 3 iterations per task/requirement. G6 reads
`.trace/convergence.json` and fails if any entry exceeds 3 iterations
without being marked blocked in STATE.md, or if a still-red requirement has
reached 3 iterations and was not escalated.

convergence.json schema:
  {
    "T3": {
      "AUTH-01": {"iterations": 2, "last_status": "fail", "last_error": "..."}
    }
  }
"""
from __future__ import annotations

import json

from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult


MAX_ITER = 3


def run(paths: SpecPaths, feature: str) -> GateResult:
    trace = paths.feature_trace(feature, "convergence.json")
    if not trace.exists():
        # Empty ledger is acceptable — nothing failed yet.
        return GateResult.passed("G6", "no convergence loop recorded (OK if no failures)")

    try:
        data = json.loads(trace.read_text(encoding="utf-8") or "{}")
    except json.JSONDecodeError as exc:
        return GateResult.failed("G6", f"malformed convergence.json: {exc}")

    state_text = paths.state_md.read_text(encoding="utf-8") if paths.state_md.exists() else ""

    violations: list[str] = []
    for task_id, reqs in data.items():
        for req_id, info in reqs.items():
            iters = int(info.get("iterations", 0))
            status = info.get("last_status", "unknown")
            if iters > MAX_ITER:
                violations.append(
                    f"{task_id}/{req_id}: {iters} iterations exceed budget ({MAX_ITER})"
                )
            if iters >= MAX_ITER and status != "pass":
                # Must be escalated in STATE.md.
                if req_id not in state_text:
                    violations.append(
                        f"{task_id}/{req_id}: hit {MAX_ITER} iterations still red but not escalated in STATE.md"
                    )

    if violations:
        return GateResult.failed(
            "G6",
            "convergence budget violated",
            violations=violations,
            hints=[
                "after 3 failed iterations, mark the requirement ❌ Blocked and add a Blocker entry to STATE.md",
                "do NOT silently retry past the budget",
            ],
        )
    return GateResult.passed("G6", f"convergence ledger OK ({len(data)} task(s))")
