# Deterministic Gates

The gates are the backbone of this skill. They replace "the LLM should remember to…" with "a script verifies and blocks if not done." Every phase transition runs a specific gate set via `tlc.py`. Exit code `0` means the agent may advance; anything else means STOP and fix.

## Exit codes

| Code | Meaning | What to do |
|------|---------|------------|
| `0` | Gate passed | Continue |
| `10` | Gate failed (workflow violation) | Read `Violations:` and `How to fix:` — fix, re-run |
| `20` | Prerequisite missing (file/structure absent) | Run the suggested `init` command first |
| `30` | Configuration error (e.g., no test runner) | Document runner in `.specs/codebase/TESTING.md` or pass `--cmd` |

## The eight gates

### G1 — Context-gathering proof
Ensures every artifact (`spec.md`, `design.md`, `tasks.md`) was preceded by a deliberate context-gathering step — a sub-agent call, a `codenavi` invocation, or justified `read_file` reads. Prevents the LLM from writing specs from imagination.

**Trace file:** `.specs/features/<slug>/.trace/context.jsonl` (append-only JSONL).

**Record an entry:**
```
tlc.py trace context --feature <slug> --phase spec|design|tasks \
       --source subagent|read_file|codenavi|spec-researcher|code-auditor \
       --query "..." --summary "findings"
```

**Fails when:** the artifact exists but no trace entry matches its phase, or entries have missing/invalid fields.

### G2 — Requirement IDs
Every `WHEN/THEN/SHALL` in `spec.md` carries a Requirement ID (e.g., `AUTH-01`, `CART-03`). IDs are unique. Every task in `tasks.md` cites at least one existing Requirement ID.

**Fails when:** a WHEN/THEN has no ID within 3 lines; an ID is duplicated; a task cites an unknown ID.

### G3 — Traceability table completeness
`spec.md` contains a markdown table `| ID | Description | Test | Status | Last Run |`. Every spec requirement has a row. Every row has a valid status from: `✅ Verified` / `Failing` / `❌ Blocked` / `⚠️ Manual-Verify-Required` / `Pending`.

**Variant `--all-green`** (feature-completion gate): every row must be `✅ Verified` or `⚠️ Manual-Verify-Required`.

### G4 — Test files exist before implementation
For every requirement in the traceability table (except `Manual-Verify-Required`), the `Test` column references at least one file path that exists in the repo. Tests may be red — they just must exist.

**Fails when:** the path in the Test column does not resolve to a real file.

### G5 — Tests were run and reconciled
For every non-manual requirement, `.trace/tests.jsonl` has an entry whose timestamp is AFTER the most recent `spec.md` modification. Optional `--require-pass` enforces latest entry status is `pass`. Optional `--priority P1` scopes the check.

**Preferred path:** run tests through `tlc.py run-tests --feature <f> --req <ID> --task <T>` — it executes and records atomically.

**Fails when:** a requirement has no test-run entry, or `spec.md` was edited after the last test run (forces re-verification).

### G6 — Convergence budget
The Ralph Loop allows max **3 iterations** of red → fix → re-run per `(task, requirement)` pair. After 3, the requirement must be escalated (marked `❌ Blocked` + entry in `STATE.md`). The ledger is `.trace/convergence.json` — auto-updated by `run-tests`.

**Fails when:** iterations > 3, or iterations ≥ 3 still red but no STATE.md escalation.

### G7 — STATE.md sweep audit
Every completion boundary (task / feature / quick / spec) appends a sweep marker to `STATE.md` declaring which sections were reviewed. Required sections: `decisions, blockers, lessons, quick, deferred, todos, preferences`. Marker must be fresh (≤ 30 minutes by default).

**Record a sweep:**
```
tlc.py sweep state --context task|feature|quick|spec --ref <id> \
       [--sections a,b,c] [--result updated|no-change]
```

**Marker format (written by the script):**
```
<!-- sweep: 2026-04-21T14:22:00Z context=task ref=T3
     sections=decisions,blockers,lessons,quick,deferred,todos,preferences
     result=updated -->
```

**Fails when:** no matching marker; marker missing required sections; marker older than the freshness window.

### G8 — ROADMAP sync
On feature / quick-task completion, `ROADMAP.md` must show the ref with a complete status marker (`✅ Complete`, `✅ Done`, `[x]`, or `Status: complete`). Also checks for **contradictions** — if any line shows the ref as complete but another line still shows Planned / In Progress, the gate fails, ensuring all rows are updated atomically.

**Update roadmap:** `tlc.py roadmap update --ref <slug> --status complete`.

### G9 — Codebase map completeness
All 7 brownfield map files (`STACK.md`, `ARCHITECTURE.md`, `CONVENTIONS.md`, `STRUCTURE.md`, `TESTING.md`, `INTEGRATIONS.md`, `CONCERNS.md`) exist under `.specs/codebase/`, each with a real `**Analyzed:** <date>` header, body size above the stub threshold, and no lingering `[TODO-MAP]` placeholders.

**Scaffold:** `tlc.py init codebase` — creates all 7 stubs + `.trace/map.jsonl`.

**Fails when:** any stub is untouched, any file is missing, or an `Analyzed:` header is still `_TBD_`.

### G10 — Codebase map exploration trace
Every one of the 7 map files has ≥1 entry in `.specs/codebase/.trace/map.jsonl` with a valid source (`subagent` / `codenavi` / `read_file` / `spec-researcher` / `code-auditor`). Proves the map was grounded in real exploration rather than invented.

**Record an entry (one per file, ideally from a parallel `Explore` subagent call):**
```
tlc.py trace map --file STACK.md --source subagent \
       --query "detect stack" --summary "node 20, react 18, drizzle ORM, vitest"
```

**Fails when:** any map file lacks a trace entry, or an entry has an invalid source/missing fields.

### G11 — Pre-implementation context trace (per task)
Before writing any code for a task, the agent must record a `context.jsonl` entry with `phase=implement` and `task=<Tn>`. This proves the implementation was preceded by deliberate exploration of the spec, design, and files to touch — not coded from memory.

**Record (after running an Explore subagent for the task):**
```
tlc.py trace context --feature <slug> --phase implement --task T3 \
       --source subagent --summary "read spec AUTH-01..03, design pattern in auth/service.ts, files: auth/handler.ts + auth/service.ts"
```

**Fails when:** `context.jsonl` has no entry with `phase=implement` and matching `task=<Tn>`, or the entry has invalid/missing fields.

### G12 — ROADMAP active status check
Before a feature can be declared *specified* (phase-advance specify), all its rows in `ROADMAP.md` must show an active or complete status — `🟢 Planned` / Pending is not acceptable once work has started.

This is the counterpart to G8: G12 gates the *start* of work (Planned → In Progress), G8 gates the *end* (any status → Complete).

**Update roadmap:** `tlc.py roadmap update --ref <slug> --status in-progress`.

**Fails when:** any line containing the ref still shows Planned or Pending status, or the ref does not appear in `ROADMAP.md` at all.

## Phase-advance suites

Rather than invoke gates one by one, advance a phase atomically:

| Command | Runs | Use when |
|---------|------|----------|
| `tlc.py phase-advance map` | G9, G10 | After writing `.specs/codebase/` before any feature work starts |
| `tlc.py phase-advance specify --feature <f>` | **G12**, G1, G2, G3 | After spec (+ optional design/tasks) is written, before implementing |
| `tlc.py phase-advance task --feature <f> --ref <Tn>` | **G11**, G4, G5 (require-pass), G6, G7(task) | Before committing a task |
| `tlc.py phase-advance feature --feature <f> [--priority P1]` | G3(all-green), G5(all-green), G6, G7(feature), G8 | Before declaring a feature / priority group complete |
| `tlc.py phase-advance quick --ref <NNN-slug>` | G7(quick), G8 | Before closing a quick task |

Each suite runs every gate in order and reports all outcomes. First failure flips the aggregate exit code to `10`.

## When a gate blocks you

1. Read the `Violations:` block — each line names the specific defect.
2. Read `How to fix:` — it states the exact command or edit to apply.
3. Apply the fix. Re-run the same gate. Only advance when it returns `0`.
4. Never modify the gate script to make the check pass — that defeats the purpose and is a workflow violation recorded in `STATE.md`.

## Why gates over prose instructions

Prose instructions rely on the LLM's attention budget. Under long contexts, competing priorities, or tool noise, the LLM skips steps — silently. Gates:

- **Fail loud** with exit codes a supervising agent or CI can enforce.
- **Are reproducible** — running the same command on the same state always yields the same result.
- **Leave an audit trail** — `.trace/` directories record every event with timestamps.
- **Compose** — `phase-advance` bundles them into transactional checkpoints.
