"""Scaffold a quick task directory."""
from __future__ import annotations

import re

from ..lib.paths import SpecPaths


TASK_TEMPLATE = """# Quick Task: {slug}

**Created:** {ts}

## Description

[One sentence — what and why.]

## Files (≤3)

- path/to/file

## Approach

[One sentence.]

## Verify

[How to prove it works — test path or manual check.]

## Mapped Requirement

<!-- Optional: if this fixes a broken requirement, reference its ID -->
- Req ID: —
- Test file: —
"""


def next_slug(paths: SpecPaths, name: str) -> str:
    paths.quick_dir.mkdir(parents=True, exist_ok=True)
    existing_numbers = []
    for child in paths.quick_dir.iterdir():
        m = re.match(r"^(\d{3})-", child.name)
        if m:
            existing_numbers.append(int(m.group(1)))
    n = (max(existing_numbers) + 1) if existing_numbers else 1
    safe = re.sub(r"[^a-z0-9-]+", "-", name.lower()).strip("-")
    return f"{n:03d}-{safe}"


def create(paths: SpecPaths, name: str) -> tuple[str, list[str]]:
    from ..lib.markdown_utils import iso_now

    slug = next_slug(paths, name)
    qdir = paths.quick_task_dir(slug)
    qdir.mkdir(parents=True, exist_ok=True)
    task_md = paths.quick_task_md(slug)
    created: list[str] = []
    if not task_md.exists():
        task_md.write_text(TASK_TEMPLATE.format(slug=slug, ts=iso_now()), encoding="utf-8")
        created.append(str(task_md))
    return slug, created
