"""Scaffold a new feature directory."""
from __future__ import annotations

from ..lib.paths import SpecPaths


SPEC_TEMPLATE = """# {title} Specification

## Problem Statement

[2-3 sentences.]

## Goals

- [ ] [Measurable outcome]

## Out of Scope

| Feature | Reason |
|---------|--------|

---

## User Stories

### P1: [Story Title] ⭐ MVP

**User Story**: As a [role], I want [capability] so that [benefit].

**Why P1**: [Justification]

**Acceptance Criteria**:

1. WHEN [event] THEN system SHALL [behavior]  <!-- {slug_upper}-01 -->
2. WHEN [event] THEN system SHALL [behavior]  <!-- {slug_upper}-02 -->

**Independent Test**: [How to demo]

---

## Edge Cases

- [Edge case]

---

## Requirement Traceability

| ID | Description | Test | Status | Last Run |
|----|-------------|------|--------|----------|
| {slug_upper}-01 | [Short description] | [tests/path.spec.ts::it] | Pending | — |
| {slug_upper}-02 | [Short description] | [tests/path.spec.ts::it] | Pending | — |
"""


def create(paths: SpecPaths, slug: str, title: str | None = None) -> list[str]:
    fdir = paths.feature_dir(slug)
    fdir.mkdir(parents=True, exist_ok=True)
    trace_dir = paths.feature_trace_dir(slug)
    trace_dir.mkdir(exist_ok=True)

    created: list[str] = []
    spec = paths.feature_spec(slug)
    if not spec.exists():
        spec.write_text(
            SPEC_TEMPLATE.format(
                title=title or slug.replace("-", " ").title(),
                slug_upper=slug.upper().replace("-", "_")[:10] or "REQ",
            ),
            encoding="utf-8",
        )
        created.append(str(spec))

    # Seed empty trace files so later appends never surprise-create them.
    for name in ("context.jsonl", "tests.jsonl"):
        f = paths.feature_trace(slug, name)
        if not f.exists():
            f.write_text("", encoding="utf-8")
            created.append(str(f))
    conv = paths.feature_trace(slug, "convergence.json")
    if not conv.exists():
        conv.write_text("{}\n", encoding="utf-8")
        created.append(str(conv))

    return created
