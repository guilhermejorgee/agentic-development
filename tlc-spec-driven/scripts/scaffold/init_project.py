"""Scaffold .specs/project/ — PROJECT.md, ROADMAP.md, STATE.md."""
from __future__ import annotations

from ..lib.markdown_utils import iso_now
from ..lib.paths import SpecPaths


PROJECT_MD = """# Project

## Vision

[One sentence describing what this project is.]

## Goals

- [ ] [Measurable goal 1]
- [ ] [Measurable goal 2]

## Non-Goals

- [Explicitly out of scope]
"""

ROADMAP_MD = """# Roadmap

## Milestones

### M1 — [Name]

| Feature / Quick | Scope | Status |
|-----------------|-------|--------|
| example-feature | Medium | Pending |
"""

STATE_MD_TEMPLATE = """# State

**Last Updated:** {ts}
**Current Work:** —

---

## Recent Decisions (Last 60 days)

_None yet._

## Active Blockers

_None._

## Lessons Learned

_None yet._

## Quick Tasks Completed

| # | Description | Date | Commit | Status |
|---|-------------|------|--------|--------|

## Deferred Ideas

_None._

## Todos

_None._

## Preferences

_None recorded._

---

<!-- sweep log appended below this line -->
"""


def create(paths: SpecPaths, force: bool = False) -> list[str]:
    created: list[str] = []
    paths.project_dir.mkdir(parents=True, exist_ok=True)
    for p, content in [
        (paths.project_md, PROJECT_MD),
        (paths.roadmap_md, ROADMAP_MD),
        (paths.state_md, STATE_MD_TEMPLATE.format(ts=iso_now())),
    ]:
        if p.exists() and not force:
            continue
        p.write_text(content, encoding="utf-8")
        created.append(str(p))
    return created
