"""G7 — STATE.md sweep audit.

Every completion boundary (task/feature/quick) must append a sweep marker to
STATE.md. The marker declares which sections were reviewed and the result.
Without this, STATE.md drifts from reality.

Marker format (single line, typically placed near the bottom of STATE.md):
  <!-- sweep: 2026-04-21T14:22Z context=task ref=T3
       sections=decisions,blockers,lessons,quick,deferred,todos,preferences
       result=updated -->

Required sections: decisions, blockers, lessons, quick, deferred, todos, preferences.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from ..lib.markdown_utils import find_sweep_markers
from ..lib.paths import SpecPaths
from ..lib.result import EXIT_MISSING, GateResult


REQUIRED_SECTIONS = {
    "decisions",
    "blockers",
    "lessons",
    "quick",
    "deferred",
    "todos",
    "preferences",
}

MAX_AGE_MINUTES = 30


def run(
    paths: SpecPaths,
    context: str,
    ref: str,
    max_age_minutes: int = MAX_AGE_MINUTES,
) -> GateResult:
    if context not in {"task", "feature", "quick", "spec"}:
        return GateResult.failed("G7", f"invalid context: {context}")

    if not paths.state_md.exists():
        return GateResult.failed(
            "G7",
            f"STATE.md not found: {paths.state_md}",
            exit_code=EXIT_MISSING,
            hints=["run: tlc.py init project"],
        )

    markers = find_sweep_markers(paths.state_md.read_text(encoding="utf-8"))
    matching = [m for m in markers if m["ctx"] == context and m["ref"] == ref]
    if not matching:
        return GateResult.failed(
            "G7",
            f"no sweep marker for {context}={ref}",
            hints=[
                f"run: tlc.py sweep state --context {context} --ref {ref} --sections {','.join(sorted(REQUIRED_SECTIONS))}",
                "sweep forces an explicit walk of every STATE.md section",
            ],
        )

    latest = matching[-1]
    sections = set(latest["sections"].split(","))
    missing = REQUIRED_SECTIONS - sections
    if missing:
        return GateResult.failed(
            "G7",
            "sweep marker missing required sections",
            violations=[f"missing: {sorted(missing)}"],
            hints=[f"re-run sweep with --sections {','.join(sorted(REQUIRED_SECTIONS))}"],
        )

    # Freshness: marker must be recent enough.
    ts_raw = latest["ts"]
    try:
        ts = datetime.strptime(ts_raw.rstrip("Z"), "%Y-%m-%dT%H:%M:%S").replace(
            tzinfo=timezone.utc
        )
    except ValueError:
        try:
            ts = datetime.strptime(ts_raw.rstrip("Z"), "%Y-%m-%dT%H:%M").replace(
                tzinfo=timezone.utc
            )
        except ValueError:
            return GateResult.failed("G7", f"unparseable sweep timestamp: {ts_raw}")

    age = datetime.now(timezone.utc) - ts
    if age > timedelta(minutes=max_age_minutes):
        return GateResult.failed(
            "G7",
            f"sweep marker is stale (age={age}, max={max_age_minutes}m)",
            hints=[f"re-run: tlc.py sweep state --context {context} --ref {ref}"],
        )

    return GateResult.passed(
        "G7", f"sweep marker valid ({context}={ref}, age={int(age.total_seconds())}s)"
    )
