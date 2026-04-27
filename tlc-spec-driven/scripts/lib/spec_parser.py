"""Parse spec.md / tasks.md / traceability tables.

All parsing is deliberately conservative: we never silently drop malformed
entries — callers receive both the parsed data and a list of parse warnings
so gates can surface precise violations.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


REQ_ID_PATTERN = re.compile(r"\b([A-Z][A-Z0-9]{1,15}-\d{2,4})\b")
WHEN_THEN_PATTERN = re.compile(
    r"^\s*\d+\.\s+WHEN\s+.+?\s+THEN\s+.+?\s+SHALL\s+.+$",
    re.IGNORECASE | re.MULTILINE,
)
TRACE_ROW_PATTERN = re.compile(
    r"^\|\s*(?P<id>[A-Z][A-Z0-9]{1,15}-\d{2,4})\s*\|"
    r"\s*(?P<desc>[^|]+?)\s*\|"
    r"\s*(?P<test>[^|]+?)\s*\|"
    r"\s*(?P<status>[^|]+?)\s*\|"
    r"\s*(?P<last_run>[^|]*?)\s*\|?\s*$",
    re.MULTILINE,
)

VALID_STATUSES = {
    "✅ Verified",
    "Verified",
    "Failing",
    "❌ Blocked",
    "Blocked",
    "⚠️ Manual-Verify-Required",
    "Manual-Verify-Required",
    "Pending",
    "Not Run",
}


@dataclass
class Requirement:
    req_id: str
    when_then: str
    priority: str | None = None  # P1, P2, P3


@dataclass
class TraceRow:
    req_id: str
    description: str
    test: str
    status: str
    last_run: str


@dataclass
class SpecDoc:
    path: Path
    raw: str
    requirements: list[Requirement] = field(default_factory=list)
    trace_rows: list[TraceRow] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def req_ids(self) -> set[str]:
        return {r.req_id for r in self.requirements}

    @property
    def traced_ids(self) -> set[str]:
        return {t.req_id for t in self.trace_rows}


def parse_spec(path: Path) -> SpecDoc:
    if not path.exists():
        return SpecDoc(path=path, raw="", warnings=[f"spec file not found: {path}"])

    raw = path.read_text(encoding="utf-8")
    doc = SpecDoc(path=path, raw=raw)

    # Collect every WHEN/THEN line. Requirement IDs must be present on the
    # same line or on the preceding heading/bullet block.
    lines = raw.splitlines()
    current_priority: str | None = None
    for i, line in enumerate(lines):
        pm = re.match(r"^###\s+(P[123])\b", line, re.IGNORECASE)
        if pm:
            current_priority = pm.group(1).upper()
            continue
        if WHEN_THEN_PATTERN.match(line):
            # Search for a Req ID on this line; if absent, scan 3 prior lines.
            window = "\n".join(lines[max(0, i - 3) : i + 1])
            ids = REQ_ID_PATTERN.findall(window)
            if not ids:
                doc.warnings.append(
                    f"WHEN/THEN at line {i + 1} has no Requirement ID within 3 lines"
                )
                continue
            req_id = ids[-1]
            doc.requirements.append(
                Requirement(
                    req_id=req_id, when_then=line.strip(), priority=current_priority
                )
            )

    # Parse traceability table rows.
    for m in TRACE_ROW_PATTERN.finditer(raw):
        doc.trace_rows.append(
            TraceRow(
                req_id=m.group("id"),
                description=m.group("desc").strip(),
                test=m.group("test").strip(),
                status=m.group("status").strip(),
                last_run=m.group("last_run").strip(),
            )
        )

    return doc


def parse_tasks(path: Path) -> tuple[list[dict], list[str]]:
    """Return a list of task dicts and warnings.

    A task is any `### Tn:` block. Each task must cite at least one Requirement
    ID inside its body.
    """
    warnings: list[str] = []
    if not path.exists():
        return [], [f"tasks file not found: {path}"]

    raw = path.read_text(encoding="utf-8")
    tasks: list[dict] = []
    current: dict | None = None
    header = re.compile(r"^###\s+(T\d+)\s*[:\-]\s*(.+)$")
    for line in raw.splitlines():
        hm = header.match(line)
        if hm:
            if current is not None:
                tasks.append(current)
            current = {"id": hm.group(1), "title": hm.group(2).strip(), "body": []}
            continue
        if current is not None:
            current["body"].append(line)
    if current is not None:
        tasks.append(current)

    for t in tasks:
        body = "\n".join(t["body"])
        t["req_ids"] = REQ_ID_PATTERN.findall(body)
        if not t["req_ids"]:
            warnings.append(f"Task {t['id']} has no mapped Requirement ID")

    return tasks, warnings
