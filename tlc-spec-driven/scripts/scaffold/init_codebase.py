"""Scaffold .specs/codebase/ — 7 brownfield map files + .trace/map.jsonl.

Each stub carries an `**Analyzed:** _TBD_` header and a `[TODO-MAP]` marker so
G9 can detect untouched templates. The empty `map.jsonl` seeds the audit trail
that G10 inspects.
"""
from __future__ import annotations

from ..lib.paths import SpecPaths


MAP_FILES: dict[str, str] = {
    "STACK.md": """# Tech Stack

**Analyzed:** _TBD_

<!-- [TODO-MAP] Replace with detected stack. See references/brownfield-mapping.md §1. -->

## Core

- Framework: _TBD_
- Language: _TBD_
- Runtime: _TBD_
- Package manager: _TBD_

## Testing

- Unit: _TBD_
- E2E: _TBD_

## External Services

- _TBD_
""",
    "ARCHITECTURE.md": """# Architecture

**Analyzed:** _TBD_

<!-- [TODO-MAP] Replace with observed patterns. See references/brownfield-mapping.md §2. -->

**Pattern:** _TBD_

## High-Level Structure

_TBD_

## Identified Patterns

### _Pattern Name_

**Location:** _TBD_
**Purpose:** _TBD_
**Example:** _TBD_

## Data Flow

### _Key Flow_

_TBD_
""",
    "CONVENTIONS.md": """# Code Conventions

**Analyzed:** _TBD_

<!-- [TODO-MAP] Extract actual naming/style patterns from 5-10 representative files. -->

## Naming Conventions

**Files:** _TBD_
**Functions/Methods:** _TBD_
**Variables:** _TBD_

## Error Handling

**Pattern:** _TBD_

## Type Safety / Documentation

**Approach:** _TBD_
""",
    "STRUCTURE.md": """# Project Structure

**Analyzed:** _TBD_

<!-- [TODO-MAP] Replace with real directory tree (max 3 levels). -->

**Root:** _TBD_

## Directory Tree

```
_TBD_
```

## Where Things Live

- UI/Interface: _TBD_
- Business Logic: _TBD_
- Data Access: _TBD_
- Configuration: _TBD_
""",
    "TESTING.md": """# Testing Infrastructure

**Analyzed:** _TBD_

<!-- [TODO-MAP] Document actual frameworks + commands. The `tlc run-tests` command
     reads the first bash block below when `--cmd` is omitted. -->

## Test Frameworks

**Unit/Integration:** _TBD_
**E2E:** _TBD_

## Test Execution

```bash
# Example — replace with the project's real command:
# npm test
```

## Test Organization

**Location:** _TBD_
**Naming:** _TBD_
""",
    "INTEGRATIONS.md": """# External Integrations

**Analyzed:** _TBD_

<!-- [TODO-MAP] Enumerate real integrations. Omit empty sections. -->

## API Integrations

### _API Name_

**Purpose:** _TBD_
**Location:** _TBD_
**Authentication:** _TBD_

## Webhooks

_None detected._

## Background Jobs

_None detected._
""",
    "CONCERNS.md": """# Concerns

**Analyzed:** _TBD_

<!-- [TODO-MAP] Document only evidence-backed concerns. See references/concerns.md. -->

## Tech Debt

_None documented yet._

## Known Bugs

_None documented yet._

## Security Gaps

_None documented yet._

## Performance Bottlenecks

_None documented yet._

## Fragile Areas

_None documented yet._
""",
}


def create(paths: SpecPaths, force: bool = False) -> list[str]:
    created: list[str] = []
    paths.codebase_dir.mkdir(parents=True, exist_ok=True)
    trace_dir = paths.codebase_trace_dir
    trace_dir.mkdir(exist_ok=True)

    for name, body in MAP_FILES.items():
        target = paths.codebase_file(name)
        if target.exists() and not force:
            continue
        target.write_text(body, encoding="utf-8")
        created.append(str(target))

    trace = paths.codebase_trace_file
    if not trace.exists():
        trace.write_text("", encoding="utf-8")
        created.append(str(trace))

    return created
