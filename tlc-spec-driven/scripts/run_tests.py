"""Project-agnostic test runner shim.

Reads `.specs/project/TESTING.md` (if present) for a canonical test command,
otherwise accepts --cmd directly. Records the outcome into tests.jsonl.
"""
from __future__ import annotations

import json
import shlex
import subprocess
from pathlib import Path

from .lib.markdown_utils import iso_now
from .lib.paths import SpecPaths
from .lib.result import EXIT_CONFIG, GateResult


def load_default_command(paths: SpecPaths) -> str | None:
    testing_md = paths.codebase_dir / "TESTING.md"
    if not testing_md.exists():
        return None
    # Extract the first fenced bash block.
    text = testing_md.read_text(encoding="utf-8")
    in_block = False
    buf: list[str] = []
    for line in text.splitlines():
        if line.strip().startswith("```"):
            if in_block:
                break
            in_block = True
            continue
        if in_block:
            buf.append(line)
    cmd = "\n".join(buf).strip()
    return cmd or None


def run_and_record(
    paths: SpecPaths,
    feature: str,
    req_id: str,
    task: str,
    iteration: int,
    cmd: str | None,
) -> GateResult:
    cmd = cmd or load_default_command(paths)
    if not cmd:
        return GateResult.failed(
            "run-tests",
            "no test command provided and .specs/codebase/TESTING.md has no bash block",
            exit_code=EXIT_CONFIG,
            hints=["pass --cmd '...' or document the runner in TESTING.md"],
        )

    proc = subprocess.run(
        cmd, shell=True, cwd=paths.root, capture_output=True, text=True
    )
    status = "pass" if proc.returncode == 0 else "fail"

    # Append JSONL entry.
    trace = paths.feature_trace(feature, "tests.jsonl")
    trace.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": iso_now(),
        "req_id": req_id,
        "task": task,
        "iter": iteration,
        "cmd": cmd,
        "status": status,
        "returncode": proc.returncode,
        "stdout_tail": proc.stdout[-2000:],
        "stderr_tail": proc.stderr[-2000:],
    }
    with trace.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # Update convergence ledger when fail.
    conv_path = paths.feature_trace(feature, "convergence.json")
    if conv_path.exists():
        data = json.loads(conv_path.read_text(encoding="utf-8") or "{}")
    else:
        data = {}
    task_entry = data.setdefault(task, {})
    req_entry = task_entry.setdefault(req_id, {"iterations": 0, "last_status": "unknown"})
    req_entry["iterations"] = max(int(req_entry.get("iterations", 0)), iteration)
    req_entry["last_status"] = status
    req_entry["last_error"] = proc.stderr[-500:] if status == "fail" else ""
    conv_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    msg = f"{status} (returncode={proc.returncode}) recorded for {req_id} iter={iteration}"
    if status == "pass":
        return GateResult.passed("run-tests", msg, status=status)
    return GateResult.failed(
        "run-tests",
        msg,
        violations=[proc.stderr[-500:] if proc.stderr else "no stderr"],
    )
