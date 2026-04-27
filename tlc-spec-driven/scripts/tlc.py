#!/usr/bin/env python3
"""tlc — Tech Lead's Club Spec-Driven orchestrator.

Single entry point for every deterministic action the skill requires. The
skill's prose instructs the LLM; this script enforces them.

Usage:
  tlc.py init project [--force]
  tlc.py init feature <slug> [--title "Title"]
  tlc.py init quick "<description>"
  tlc.py init codebase [--force]

  tlc.py trace context --feature <slug> --phase spec|design|tasks|implement \
                       --source subagent|read_file|codenavi|... \
                       --query "..." --summary "..."
  tlc.py trace test-run --feature <slug> --req <ID> --task <T> \
                        --cmd "..." --status pass|fail --iter <N>
  tlc.py trace map --file STACK.md|ARCHITECTURE.md|... \
                   --source subagent|codenavi|read_file \
                   --query "..." --summary "..."

  tlc.py run-tests --feature <slug> --req <ID> --task <T> \
                   [--cmd "..."] [--iter <N>]

  tlc.py sweep state --context task|feature|quick|spec --ref <id> \
                     [--sections a,b,c] [--result updated|no-change]
  tlc.py roadmap update --ref <slug> --status pending|in-progress|complete

  tlc.py gate <g1..g10> [--feature <slug>] [--req <id>...] [--all-green] \
                        [--priority P1|P2|P3] [--context ...] [--ref ...]
  tlc.py phase-advance specify|task|feature|quick|map \
                       --feature <slug> [--ref <id>] [--priority P1]

Exit codes (see lib/result.py): 0 ok · 10 fail · 20 missing · 30 config.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Allow running from anywhere — package-relative imports.
SELF = Path(__file__).resolve()
sys.path.insert(0, str(SELF.parent.parent))  # so `scripts` is importable as a package

from scripts.gates import (  # noqa: E402
    g1_context_trace,
    g2_requirement_ids,
    g3_traceability,
    g4_tests_exist,
    g5_tests_pass,
    g6_convergence_budget,
    g7_state_sweep,
    g8_roadmap_sync,
    g9_codebase_map_complete,
    g10_codebase_map_trace,
    g11_preimpl_context,
    g12_roadmap_active,
)
from scripts.lib.markdown_utils import iso_now  # noqa: E402
from scripts.lib.paths import resolve  # noqa: E402
from scripts.lib.result import EXIT_FAIL, EXIT_OK, GateResult  # noqa: E402
from scripts.run_tests import run_and_record  # noqa: E402
from scripts.scaffold import init_codebase, init_feature, init_project, init_quick  # noqa: E402


GATE_FUNCS = {
    "G1": g1_context_trace.run,
    "G2": g2_requirement_ids.run,
    "G3": g3_traceability.run,
    "G4": g4_tests_exist.run,
    "G5": g5_tests_pass.run,
    "G6": g6_convergence_budget.run,
    "G7": g7_state_sweep.run,
    "G8": g8_roadmap_sync.run,
    "G9": g9_codebase_map_complete.run,
    "G10": g10_codebase_map_trace.run,
    "G11": g11_preimpl_context.run,
    "G12": g12_roadmap_active.run,
}


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="tlc")
    p.add_argument("--root", default=None, help="project root (default: cwd)")
    p.add_argument("--json", action="store_true", help="emit JSON result")
    sub = p.add_subparsers(dest="command", required=True)

    # init
    init = sub.add_parser("init")
    init_sub = init.add_subparsers(dest="what", required=True)
    ip = init_sub.add_parser("project")
    ip.add_argument("--force", action="store_true")
    ifp = init_sub.add_parser("feature")
    ifp.add_argument("slug")
    ifp.add_argument("--title", default=None)
    iq = init_sub.add_parser("quick")
    iq.add_argument("description")
    ic = init_sub.add_parser("codebase")
    ic.add_argument("--force", action="store_true")

    # trace
    tr = sub.add_parser("trace")
    tr_sub = tr.add_subparsers(dest="trace_kind", required=True)
    tc = tr_sub.add_parser("context")
    tc.add_argument("--feature", required=True)
    tc.add_argument("--phase", choices=["spec", "design", "tasks", "implement"], required=True)
    tc.add_argument("--task", default=None, help="task ref (e.g. T3) — required for phase=implement")
    tc.add_argument(
        "--source",
        required=True,
        choices=["subagent", "read_file", "codenavi", "spec-researcher", "code-auditor"],
    )
    tc.add_argument("--query", default="")
    tc.add_argument("--summary", required=True)
    tt = tr_sub.add_parser("test-run")
    tt.add_argument("--feature", required=True)
    tt.add_argument("--req", required=True)
    tt.add_argument("--task", required=True)
    tt.add_argument("--cmd", required=True)
    tt.add_argument("--status", required=True, choices=["pass", "fail"])
    tt.add_argument("--iter", type=int, required=True, dest="iteration")
    tm = tr_sub.add_parser("map")
    tm.add_argument(
        "--file",
        required=True,
        help="target map file (e.g. STACK.md, ARCHITECTURE.md, ...)",
    )
    tm.add_argument(
        "--source",
        required=True,
        choices=["subagent", "codenavi", "read_file", "spec-researcher", "code-auditor"],
    )
    tm.add_argument("--query", default="")
    tm.add_argument("--summary", required=True)

    # run-tests
    rt = sub.add_parser("run-tests")
    rt.add_argument("--feature", required=True)
    rt.add_argument("--req", required=True)
    rt.add_argument("--task", required=True)
    rt.add_argument("--cmd", default=None)
    rt.add_argument("--iter", type=int, default=1, dest="iteration")

    # sweep
    sw = sub.add_parser("sweep")
    sw_sub = sw.add_subparsers(dest="sweep_kind", required=True)
    ss = sw_sub.add_parser("state")
    ss.add_argument("--context", required=True, choices=["task", "feature", "quick", "spec"])
    ss.add_argument("--ref", required=True)
    ss.add_argument(
        "--sections",
        default="decisions,blockers,lessons,quick,deferred,todos,preferences",
    )
    ss.add_argument("--result", default="updated", choices=["updated", "no-change"])

    # roadmap
    rm = sub.add_parser("roadmap")
    rm_sub = rm.add_subparsers(dest="roadmap_kind", required=True)
    ru = rm_sub.add_parser("update")
    ru.add_argument("--ref", required=True)
    ru.add_argument(
        "--status", required=True, choices=["pending", "in-progress", "complete"]
    ), "map"

    # gate
    g = sub.add_parser("gate")
    g.add_argument("name", choices=sorted(GATE_FUNCS))
    g.add_argument("--feature", default=None)
    g.add_argument("--req", action="append", default=[])
    g.add_argument("--all-green", action="store_true", dest="all_green")
    g.add_argument("--priority", default=None)
    g.add_argument("--context", default=None)
    g.add_argument("--ref", default=None)
    g.add_argument("--require-pass", action="store_true", dest="require_pass")

    # phase-advance
    pa = sub.add_parser("phase-advance")
    pa.add_argument("phase", choices=["map", "specify", "task", "feature", "quick"])
    pa.add_argument("--feature", default=None)
    pa.add_argument("--ref", default=None)
    pa.add_argument("--priority", default=None)

    return p


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------


def cmd_init(args, paths) -> GateResult:
    if args.what == "project":
        created = init_project.create(paths, force=args.force)
        return GateResult.passed(
            "init-project",
            f"project scaffolded ({len(created)} file(s))",
            created=created,
        )
    if args.what == "feature":
        created = init_feature.create(paths, args.slug, args.title)
        return GateResult.passed(
            "init-feature",
            f"feature '{args.slug}' scaffolded ({len(created)} file(s))",
            created=created,
        )
    if args.what == "quick":
        slug, created = init_quick.create(paths, args.description)
        return GateResult.passed(
            "init-quick",
            f"quick task '{slug}' scaffolded ({len(created)} file(s))",
            slug=slug,
            created=created,
        )
    if args.what == "codebase":
        created = init_codebase.create(paths, force=args.force)
        return GateResult.passed(
            "init-codebase",
            f"codebase map scaffolded ({len(created)} file(s))",
            created=created,
        )
    return GateResult.failed("init", f"unknown target: {args.what}")


def cmd_trace(args, paths) -> GateResult:
    if args.trace_kind == "context":
        if args.phase == "implement" and not args.task:
            return GateResult.failed(
                "trace-context",
                "--task <Tn> is required when --phase implement",
                hints=["example: tlc.py trace context --feature f --phase implement --task T3 --source subagent --summary '...'"],
            )
        f = paths.feature_trace(args.feature, "context.jsonl")
        f.parent.mkdir(parents=True, exist_ok=True)
        entry: dict = {
            "ts": iso_now(),
            "phase": args.phase,
            "source": args.source,
            "query": args.query,
            "summary": args.summary,
        }
        if args.phase == "implement" and args.task:
            entry["task"] = args.task
        with f.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return GateResult.passed("trace-context", f"recorded {args.phase}/{args.source}")
    if args.trace_kind == "test-run":
        f = paths.feature_trace(args.feature, "tests.jsonl")
        f.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "ts": iso_now(),
            "req_id": args.req,
            "task": args.task,
            "iter": args.iteration,
            "cmd": args.cmd,
            "status": args.status,
        }
        with f.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return GateResult.passed("trace-test-run", f"recorded {args.req} iter={args.iteration} {args.status}")
    if args.trace_kind == "map":
        f = paths.codebase_trace_file
        f.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "ts": iso_now(),
            "file": args.file,
            "source": args.source,
            "query": args.query,
            "summary": args.summary,
        }
        with f.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return GateResult.passed(
            "trace-map", f"recorded {args.file}/{args.source}"
        )
    return GateResult.failed("trace", f"unknown kind: {args.trace_kind}")


def cmd_run_tests(args, paths) -> GateResult:
    return run_and_record(
        paths,
        feature=args.feature,
        req_id=args.req,
        task=args.task,
        iteration=args.iteration,
        cmd=args.cmd,
    )


def cmd_sweep(args, paths) -> GateResult:
    if args.sweep_kind != "state":
        return GateResult.failed("sweep", f"unknown kind: {args.sweep_kind}")
    if not paths.state_md.exists():
        return GateResult.failed(
            "sweep-state",
            f"STATE.md not found: {paths.state_md}",
            hints=["run: tlc.py init project"],
        )
    marker = (
        f"<!-- sweep: {iso_now()} context={args.context} ref={args.ref} "
        f"sections={args.sections} result={args.result} -->\n"
    )
    with paths.state_md.open("a", encoding="utf-8") as fh:
        fh.write(marker)
    return GateResult.passed(
        "sweep-state", f"sweep marker appended ({args.context}={args.ref})"
    )


def cmd_roadmap(args, paths) -> GateResult:
    if args.roadmap_kind != "update":
        return GateResult.failed("roadmap", f"unknown kind: {args.roadmap_kind}")
    if not paths.roadmap_md.exists():
        return GateResult.failed(
            "roadmap-update",
            f"ROADMAP.md not found: {paths.roadmap_md}",
            hints=["run: tlc.py init project"],
        )
    text = paths.roadmap_md.read_text(encoding="utf-8")
    status_label = {
        "pending": "Pending",
        "in-progress": "In Progress",
        "complete": "✅ Complete",
    }[args.status]

    lines = text.splitlines()
    match_count = 0
    new_lines: list[str] = []
    for line in lines:
        if args.ref in line and "|" in line:
            # Replace trailing status cell (works for any number of columns).
            parts = line.rsplit("|", 2)
            if len(parts) == 3:
                new_lines.append(f"{parts[0]}| {status_label} |")
                match_count += 1
                continue
        new_lines.append(line)

    if not match_count:
        return GateResult.failed(
            "roadmap-update",
            f"'{args.ref}' not found in any table row in ROADMAP.md",
            hints=[
                "add the feature/quick ref to the relevant milestone section in ROADMAP.md first,",
                "then re-run: tlc.py roadmap update --ref {r} --status {s}".format(
                    r=args.ref, s=args.status
                ),
                "the ref must appear in a pipe-delimited table row (| ref | ... |)",
            ],
        )

    paths.roadmap_md.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    return GateResult.passed(
        "roadmap-update",
        f"'{args.ref}' → {status_label} ({match_count} row(s) updated)",
    )


def cmd_gate(args, paths) -> GateResult:
    fn = GATE_FUNCS[args.name]
    # Dispatch with the arguments each gate actually needs.
    if args.name == "G1":
        return fn(paths, args.feature)
    if args.name == "G2":
        return fn(paths, args.feature)
    if args.name == "G3":
        return fn(paths, args.feature, all_green=args.all_green)
    if args.name == "G9":
        return fn(paths)
    if args.name == "G10":
        return fn(paths)
    if args.name == "G4":
        return fn(paths, args.feature, req_ids=args.req or None)
    if args.name == "G5":
        return fn(
            paths,
            args.feature,
            require_pass=args.require_pass,
            priority=args.priority,
        )
    if args.name == "G6":
        return fn(paths, args.feature)
    if args.name == "G7":
        return fn(paths, args.context or "task", args.ref or "")
    if args.name == "G8":
        return fn(paths, args.ref or args.feature or "")
    if args.name == "G11":
        if not args.feature or not args.ref:
            return GateResult.failed("gate", "G11 requires --feature and --ref <task>")
        return fn(paths, args.feature, args.ref)
    if args.name == "G12":
        return fn(paths, args.ref or args.feature or "")
    return GateResult.failed("gate", f"dispatch missing for {args.name}")


def cmd_phase_advance(args, paths) -> GateResult:
    # Aggregate gate runs. First failure exits with EXIT_FAIL.
    suite: list[tuple[str, callable]] = []
    if args.phase == "specify":
        if not args.feature:
            return GateResult.failed("phase-advance", "--feature required")
        suite = [
            ("G12", lambda: g12_roadmap_active.run(paths, args.feature)),
            ("G1", lambda: g1_context_trace.run(paths, args.feature)),
            ("G2", lambda: g2_requirement_ids.run(paths, args.feature)),
            ("G3", lambda: g3_traceability.run(paths, args.feature)),
        ]
    elif args.phase == "task":
        if not args.feature or not args.ref:
            return GateResult.failed("phase-advance", "--feature and --ref (task id) required")
        suite = [
            ("G11", lambda: g11_preimpl_context.run(paths, args.feature, args.ref)),
            ("G4", lambda: g4_tests_exist.run(paths, args.feature)),
            ("G5", lambda: g5_tests_pass.run(paths, args.feature, require_pass=True)),
            ("G6", lambda: g6_convergence_budget.run(paths, args.feature)),
            ("G7", lambda: g7_state_sweep.run(paths, "task", args.ref)),
        ]
    elif args.phase == "feature":
        if not args.feature:
            return GateResult.failed("phase-advance", "--feature required")
        suite = [
            ("G3-all-green", lambda: g3_traceability.run(paths, args.feature, all_green=True)),
            (
                "G5-all-green",
                lambda: g5_tests_pass.run(
                    paths, args.feature, require_pass=True, priority=args.priority
                ),
            ),
            ("G6", lambda: g6_convergence_budget.run(paths, args.feature)),
            ("G7", lambda: g7_state_sweep.run(paths, "feature", args.feature)),
            ("G8", lambda: g8_roadmap_sync.run(paths, args.feature)),
        ]
    elif args.phase == "quick":
        if not args.ref:
            return GateResult.failed("phase-advance", "--ref <quick-slug> required")
        suite = [
            ("G7", lambda: g7_state_sweep.run(paths, "quick", args.ref)),
            ("G8", lambda: g8_roadmap_sync.run(paths, args.ref)),
        ]
    elif args.phase == "map":
        suite = [
            ("G9", lambda: g9_codebase_map_complete.run(paths)),
            ("G10", lambda: g10_codebase_map_trace.run(paths)),
        ]

    reports: list[str] = []
    failed = False
    for name, runner in suite:
        r = runner()
        reports.append(f"  [{name}] {'✅' if r.ok else '❌'} {r.message}")
        if not r.ok:
            failed = True
            if r.violations:
                reports.extend(f"      - {v}" for v in r.violations)
            if r.hints:
                reports.extend(f"      → {h}" for h in r.hints)
    summary = "\n".join(reports)
    if failed:
        return GateResult.failed(
            f"phase-advance:{args.phase}",
            "one or more gates failed",
            violations=reports,
        )
    return GateResult.passed(f"phase-advance:{args.phase}", f"all gates passed\n{summary}")


# ---------------------------------------------------------------------------


def main() -> None:
    parser = _parser()
    args = parser.parse_args()
    paths = resolve(args.root)

    handlers = {
        "init": cmd_init,
        "trace": cmd_trace,
        "run-tests": cmd_run_tests,
        "sweep": cmd_sweep,
        "roadmap": cmd_roadmap,
        "gate": cmd_gate,
        "phase-advance": cmd_phase_advance,
    }
    fn = handlers.get(args.command)
    if fn is None:
        parser.error(f"unknown command: {args.command}")
    result = fn(args, paths)
    result.emit(json_output=args.json)


if __name__ == "__main__":
    main()
