---
name: tlc-spec-driven
description: Project and feature planning with a living-spec process enforced by deterministic Python gates (tlc.py) that block phase transitions until sub-agent context is recorded, Requirement IDs and traceability are complete, tests exist and are re-run after spec edits, convergence budget is respected, STATE.md is swept, ROADMAP.md is synced, and brownfield codebase maps are complete and trace-backed. Triggers on "initialize project", "map codebase", "specify feature", "discuss feature", "design", "tasks", "implement", "validate", "verify work", "UAT", "quick fix", "quick task", "pause work", "resume work", "run gate", "phase advance", "sweep state". Do NOT use for architecture decomposition analysis (use architecture skills) or technical design docs (use create-technical-design-doc).
license: CC-BY-4.0
metadata:
  author: Felipe Rodrigues - github.com/felipfr
  version: 3.0.0
---

# Tech Lead's Club - Spec-Driven Development

Plan and implement projects with precision. Granular tasks. Clear dependencies. Right tools. Zero ceremony. **Deterministic gates enforced by a Python orchestrator at every phase transition — the LLM cannot advance until gates return exit code 0.**

```
┌──────────────────────────────────────────────────────────────────┐
│                  SPECIFY (unified generation)                     │
│                                                                  │
│    spec.md → (context.md) → (design.md) → (tasks.md)             │
│    always     if gray         if needed     if needed            │
│               areas                                              │
└──────────────────────────────────────────────────────────────────┘
                          ↓  tlc phase-advance specify  (G12 G1 G2 G3)
                user requests implementation
                          ↓
                   ┌─────────────┐          tlc phase-advance task
                   │   EXECUTE   │──────→   (G4 G5 G6 G7 per task)
                   └─────────────┘          tlc phase-advance feature
                                            (G3 G5 G6 G7 G8 on close)
```

## Deterministic Gates — Non-Skippable Backbone

Every transition in this workflow is enforced by a Python script: `python3 ~/.copilot/skills/tlc-spec-driven/scripts/tlc.py`. The skill's prose describes what to do; the script verifies it was actually done. Eight gates, exit codes, audit trails in `.specs/features/<slug>/.trace/`.

**One-time alias** (use in every session):

```bash
alias tlc='python3 ~/.copilot/skills/tlc-spec-driven/scripts/tlc.py'
```

**Gates at a glance:**

| Gate | Enforces | Blocks when |
|------|----------|-------------|
| G1 | Context-gathering proof (sub-agent OR justified read_file) recorded before each artifact | No context trace entry for the artifact's phase |
| G2 | Every WHEN/THEN has a unique Requirement ID; every task cites an existing ID | ID missing, duplicated, or referenced but not defined |
| G3 | Traceability table covers every Req ID with a valid status | Row missing, unknown status, or `--all-green` not met |
| G4 | Test file exists (red or green) before implementation | Test column has no path, or path does not exist |
| G5 | `tests.jsonl` has a recorded run AFTER the latest spec edit | Entry missing, stale, or `--require-pass` not met |
| G6 | Max 3 Ralph-loop iterations per task/requirement before escalation | >3 iterations, or 3 still red without STATE.md escalation |
| G7 | STATE.md sweep marker exists, covers all required sections, is fresh | No marker, missing sections, or older than 30 min |
| G8 | ROADMAP.md shows the feature/quick with complete status; detects contradictory rows | Ref missing, not complete, or some rows still show incomplete status |
| G9 | Brownfield map (`.specs/codebase/`) has all 7 files filled (no `[TODO-MAP]`, non-TBD `Analyzed` header) | Stub not filled or file missing |
| G10 | Each map file has ≥1 exploration trace entry (subagent / codenavi / read_file) | Any map file lacks a trace or entry has invalid source |
| G11 | Pre-implementation `context.jsonl` entry exists for the task (`phase=implement`, `task=<Tn>`) | No exploration recorded before coding started |
| G12 | ROADMAP.md shows the feature as In Progress or Complete — not still Planned/Pending | Ref missing, or any row still shows 🟢 Planned / Pending |

**Phase-advance commands (run these at every transition):**

| Transition | Command | Suite |
|------------|---------|-------|
| Codebase map done → ready to spec features | `tlc phase-advance map` | G9, G10 |
| Spec finished → ready to implement | `tlc phase-advance specify --feature <slug>` | **G12**, G1, G2, G3 |
| Task finished → commit | `tlc phase-advance task --feature <slug> --ref <Tn>` | **G11**, G4, G5 (require-pass), G6, G7(task) |
| Feature / priority group done | `tlc phase-advance feature --feature <slug> [--priority P1]` | G3(all-green), G5(all-green), G6, G7(feature), G8 |
| Quick task done | `tlc phase-advance quick --ref <NNN-slug>` | G7(quick), G8 |

**Rule:** if any gate returns exit code ≠ 0, STOP. Read the `Violations:` and `How to fix:` sections, apply the fix, re-run the same command. Never skip a gate. Never edit gate scripts to make checks pass. See [gates.md](references/gates.md) for full semantics and [scripts-contract.md](references/scripts-contract.md) for the complete CLI.

## Auto-Sizing: The Core Principle

**The complexity determines the depth, not a fixed pipeline.** Before starting any feature, assess its scope and apply only what's needed:

| Scope       | What                     | Specify                                                 | Design                                          | Tasks                         | Execute                                               |
| ----------- | ------------------------ | ------------------------------------------------------- | ----------------------------------------------- | ----------------------------- | ----------------------------------------------------- |
| **Small**   | ≤3 files, one sentence   | **Quick mode** — skip pipeline entirely                 | -                                               | -                             | -                                                     |
| **Medium**  | Clear feature, <10 tasks | Spec (brief)                                            | Skip — design inline                            | Skip — tasks implicit         | Implement + verify                                    |
| **Large**   | Multi-component feature  | Full spec + requirement IDs                             | Architecture + components                       | Full breakdown + dependencies | Implement + verify per task                           |
| **Complex** | Ambiguity, new domain    | Full spec + [discuss gray areas](references/discuss.md) | [Research](references/design.md) + architecture | Breakdown + parallel plan     | Implement + [interactive UAT](references/validate.md) |

**Rules:**

- **Specify generates all planning artifacts at once** — spec.md, and optionally context.md, design.md, tasks.md based on complexity. The agent auto-sizes and produces everything needed in a single pass. **Only implementation requires a separate user request.**
- **Design is auto-generated within Specify** when the feature is Large or Complex (architectural decisions, new patterns, component interactions). For Medium scope, design is inlined in spec.md.
- **Tasks is auto-generated within Specify** when there are >3 steps or complex dependencies. For Medium scope, tasks are implicit in Execute.
- **Discuss is triggered within Specify** only when the agent detects ambiguous gray areas that need user input — this is the only interactive pause during spec generation.
- **Interactive UAT is triggered within Execute** only for user-facing features with complex behavior
- **Quick mode** is the express lane — generates TASK.md upfront, implementation on user request
- **Every implementation requires tests or explicit verification artifacts derived from the spec requirements.**
- **Use `Explore` sub-agents** during spec generation to gather codebase context without bloating the main conversation window (see [specify.md](references/specify.md) for detailed strategy).

**Safety valve:** Even when Tasks is skipped, Execute ALWAYS starts by listing atomic steps inline (see [implement.md](references/implement.md)). If that listing reveals >5 steps or complex dependencies, STOP and create a formal `tasks.md` — the Tasks phase was wrongly skipped.

**Deterministic enforcement:** regardless of scope, every artifact written to `.specs/features/<f>/` must be preceded by `tlc trace context` (G1) and followed by `tlc phase-advance specify` before implementation. Quick mode uses `tlc init quick` + `tlc phase-advance quick` on close.

## Spec as Source of Truth — Non-Negotiable Rules

`spec.md` is the contract. Each rule below is enforced by a specific gate — the LLM's role is to comply; the script is the judge.

1. **Every task declares its requirements.** → enforced by **G2** (`tlc gate G2`). A task with no mapped Req ID fails the gate. Fix the spec before writing code.

2. **Every requirement has a test signal.** → enforced by **G3** (table coverage) and **G4** (test file exists). Requirements that cannot be automated must be explicitly marked `⚠️ Manual-Verify-Required` in the traceability status column — the gates recognize and skip these.

3. **Convergence Loop is mandatory.** → enforced by **G6** (budget ≤ 3). Run tests via `tlc run-tests --feature <f> --req <ID> --task <T> --iter <N>`; it updates both `tests.jsonl` and `convergence.json` atomically. After the 3rd failed iteration, mark the requirement `❌ Blocked` in the traceability table AND add a Blocker entry to `STATE.md` referencing the Req ID — G6 verifies both happened.

4. **Feature-level convergence gate.** → enforced by **G3 `--all-green` + G5 `--require-pass` + G8** inside `tlc phase-advance feature`. The feature is not complete until every P1 requirement is `✅ Verified` or `⚠️ Manual-Verify-Required`, the last test run for each is green, and ROADMAP.md is updated.

5. **STATE.md Sweep at every completion boundary.** → enforced by **G7**. Walk every section (Recent Decisions, Active Blockers, Lessons Learned, Quick Tasks, Deferred Ideas, Todos, Preferences), write your updates, then record the sweep with `tlc sweep state --context task|feature|quick|spec --ref <id>`. G7 requires the marker to be fresh (≤ 30 min) and to cover all required sections. See [state-management.md](references/state-management.md).

See [implement.md](references/implement.md) for the per-task loop, [validate.md](references/validate.md) for the feature-level gate, and [gates.md](references/gates.md) for gate internals.

## Project Structure

```
.specs/
├── project/
│   ├── PROJECT.md      # Vision & goals
│   ├── ROADMAP.md      # Features & milestones
│   └── STATE.md        # Memory: decisions, blockers, lessons, todos, deferred ideas
├── codebase/           # Brownfield analysis (existing projects)
│   ├── STACK.md
│   ├── ARCHITECTURE.md
│   ├── CONVENTIONS.md
│   ├── STRUCTURE.md
│   ├── TESTING.md
│   ├── INTEGRATIONS.md
│   └── CONCERNS.md
├── features/           # Feature specifications
│   └── [feature]/
│       ├── spec.md     # Requirements with traceable IDs
│       ├── context.md  # User decisions for gray areas (only when discuss is triggered)
│       ├── design.md   # Architecture & components (only for Large/Complex)
│       └── tasks.md    # Atomic tasks with verification (only for Large/Complex)
└── quick/              # Ad-hoc tasks (quick mode)
    └── NNN-slug/
        ├── TASK.md
        └── SUMMARY.md
```

## Spec Maintenance

This skill treats `.specs/` as living documentation and the source of truth. Before starting any work, identify existing related specs or quick-task records and load them.

- Update the related spec instead of creating a duplicate spec whenever possible.
- If a new implementation changes or supersedes an old spec, mark the old spec as deprecated with a clear banner and link to the new spec.
- Record the relationship in the new spec and update `.specs/project/ROADMAP.md` and `.specs/project/STATE.md` as part of completion.
- For quick fixes, still create a `.specs/quick/NNN-slug` record, update `STATE.md`, and link the work to the affected feature or broken area.

This prevents stale documentation and preserves project truth across fixes and feature work.

## Workflow

**New project:**

1. `tlc init project` → scaffolds PROJECT.md + ROADMAP.md + STATE.md
2. For each feature:
   1. `tlc init feature <slug>` → scaffolds spec.md + `.trace/` skeleton
   2. `tlc roadmap update --ref <slug> --status in-progress` → move feature out of 🟢 Planned
   3. Run sub-agent(s) for context → `tlc trace context --feature <slug> --phase spec --source subagent --summary "..."`
   4. Write spec.md (+ design.md / tasks.md if Large/Complex — each with its own `trace context --phase design|tasks`)
   5. `tlc phase-advance specify --feature <slug>` (G12 G1 G2 G3) — fix until green
   5. User requests implementation → Execute loop (see below)

**Existing codebase:**

1. Map codebase → 7 brownfield docs
2. `tlc init project`
3. Same feature loop as above

**Execute loop (per task):**

1. State Pre-Implementation block (mapped Req IDs, assumptions, files, tests, success)
2. Write failing tests first → `tlc gate G4 --feature <f>` must pass
3. Implement
4. `tlc run-tests --feature <f> --req <ID> --task <T> --iter <N>` (records outcome)
5. Update traceability status in spec.md
6. `tlc sweep state --context task --ref <Tn>` after walking STATE.md sections
7. `tlc phase-advance task --feature <f> --ref <Tn>` → commit only if green

**Feature close:** `tlc roadmap update --ref <slug> --status complete` → `tlc sweep state --context feature --ref <slug>` → `tlc phase-advance feature --feature <slug>`.

**Quick mode:** `tlc init quick "description"` → TASK.md generated → implement + tests → `tlc run-tests` → `tlc sweep state --context quick --ref <NNN-slug>` → `tlc roadmap update` → `tlc phase-advance quick --ref <NNN-slug>`.

## Context Loading Strategy

**Base load (~15k tokens):**

- PROJECT.md (if exists)
- ROADMAP.md (when planning/working on features)
- STATE.md (persistent memory)

**On-demand load:**

- Codebase docs (when working in existing project)
- CONCERNS.md (when planning features that touch flagged areas, estimating risk, or modifying fragile components)
- spec.md (when working on specific feature)
- context.md (when designing or implementing from user decisions)
- design.md (when implementing from design)
- tasks.md (when executing tasks)

**Never load simultaneously:**

- Multiple feature specs
- Multiple architecture docs
- Archived documents

**Target:** <40k tokens total context
**Reserve:** 160k+ tokens for work, reasoning, outputs
**Monitoring:** Display status when >40k (see [context-limits.md](references/context-limits.md))

**Sub-agent strategy for unified generation:**

During unified spec generation, delegate codebase discovery to `Explore` sub-agents instead of loading files directly into the main context. This is critical for Large/Complex features where multiple artifacts are generated in sequence.

| Before generating | Sub-agent query scope | Purpose |
|-------------------|-----------------------|---------|
| spec.md | Existing features, related specs, domain patterns | Accurate scope and requirements |
| design.md | Architecture, existing components, reusable code, patterns | Architecture overview and code reuse analysis |
| tasks.md | File structure, existing implementations, test patterns | Granular task definitions with accurate file paths |

Each sub-agent returns a focused summary. The main context stays lean for reasoning, writing, and user interaction. If `Explore` is unavailable, use targeted `read_file` calls and keep context lean.

## Commands

**Project-level:**
| Trigger Pattern | Reference |
|----------------|-----------|
| Initialize project, setup project | [project-init.md](references/project-init.md) |
| Create roadmap, plan features | [roadmap.md](references/roadmap.md) |
| Map codebase, analyze existing code | [brownfield-mapping.md](references/brownfield-mapping.md) — scaffolded by `tlc init codebase`; closed by `tlc phase-advance map` (G9 + G10) |
| Document concerns, find tech debt, what's risky | [concerns.md](references/concerns.md) |
| Record decision, log blocker, add todo | [state-management.md](references/state-management.md) |
| Pause work, end session | [session-handoff.md](references/session-handoff.md) |
| Resume work, continue | [session-handoff.md](references/session-handoff.md) |

**Feature-level (auto-sized):**
| Trigger Pattern | Reference |
|----------------|-----------|
| Specify feature, define requirements | [specify.md](references/specify.md) — generates all planning artifacts at once (spec + context + design + tasks as needed) |
| Discuss feature, capture context, how should this work | [discuss.md](references/discuss.md) — auto-triggered within Specify when gray areas detected |
| Design feature, architecture | [design.md](references/design.md) — auto-generated within Specify for Large/Complex scope |
| Break into tasks, create tasks | [tasks.md](references/tasks.md) — auto-generated within Specify for Large/Complex scope |
| Implement task, build, execute | [implement.md](references/implement.md) |
| Validate, verify, test, UAT, walk me through it | [validate.md](references/validate.md) |
| Quick fix, quick task, small change, bug fix | [quick-mode.md](references/quick-mode.md) — generates TASK.md upfront, implementation on request |

**Deterministic infrastructure:**
| Trigger Pattern | Reference |
|----------------|-----------|
| Run gate, check gate, verify phase, phase advance | [gates.md](references/gates.md) |
| tlc.py, script contract, CLI reference | [scripts-contract.md](references/scripts-contract.md) |

## Skill Integrations

This skill coexists with other skills. Before specific tasks, check if complementary skills are installed and prefer them when available.

### Diagrams → mermaid-studio

Whenever the workflow requires creating or updating a diagram (architecture overviews, data flows, component diagrams, sequence diagrams, etc.), **always** check if the `mermaid-studio` skill is installed in the user's environment before proceeding. If it is installed, delegate all diagram creation and rendering to it. If it is not installed, proceed with inline mermaid code blocks as usual and recommend the user install `mermaid-studio` for richer diagram capabilities (rendering to SVG/PNG, validation, theming, etc.). Display this recommendation at most once per session.

### Code Exploration → codenavi

Whenever the workflow requires exploring or discovering things in an existing repository (brownfield mapping, code reuse analysis, pattern identification, dependency tracing, etc.), first check if the `Explore` subagent is available and use it for file discovery, learning project structure, and understanding existing code. If `Explore` is unavailable, prefer `codenavi` for code navigation and analysis. Only if neither is available, fall back to the built-in code analysis tools (see [code-analysis.md](references/code-analysis.md)).

Use multiple subagents where appropriate: `Explore` for discovery, `codenavi` for code understanding, `spec-researcher` for report analysis, and `code-auditor` for root-cause review. If subagents are available, make their use explicit in the workflow and surface their findings before implementation.

If `Explore` is not installed, recommend it once per session for better codebase exploration. Display this recommendation at most once per session.

### Pre-existing Research → spec-researcher / code-auditor

When the user provides a report from `spec-researcher` or `code-auditor` (attached via `#file:`, referenced by path, or mentioned in the message), **always read it before starting any phase**. These reports contain pre-analyzed context that feeds directly into the spec pipeline:

| Source | File pattern | Contains |
|--------|-------------|----------|
| `spec-researcher` | `reports/research-*.md` | Impact analysis, proposals, test gaps, affected specs, handoff context |
| `code-auditor` | `reports/audit-*.md` | Root-cause chains, severity classification, anti-patterns, corrective proposals, affected specs |

Extract requirements, constraints, and scope directly from the report instead of asking the user to re-explain what is already documented. Only ask follow-up questions for gaps or decisions the report did not cover. If the user says "specify feature X" and a file matching `reports/research-*-X.md` or `reports/audit-*-X.md` exists, read it proactively.

## Knowledge Verification Chain

When researching, designing, or making any technical decision, follow this chain in strict order. Never skip steps.

```
Step 1: Codebase → check existing code, conventions, and patterns already in use
Step 2: Project docs → README, docs/, inline comments, .specs/codebase/
Step 3: Context7 MCP → resolve library ID, then query for current API/patterns
Step 4: Web search → official docs, reputable sources, community patterns
Step 5: Flag as uncertain → "I'm not certain about X — here's my reasoning, but verify"
```

**Rules:**

- Never skip to Step 5 if Steps 1-4 are available
- Step 5 is ALWAYS flagged as uncertain — never presented as fact
- **NEVER assume or fabricate.** If you cannot find an answer, say "I don't know" or "I couldn't find documentation for this". Inventing APIs, patterns, or behaviors causes cascading failures across design → tasks → implementation. Uncertainty is always preferable to fabrication.

## Output Behavior

**Model guidance:** After completing lightweight tasks (validation, state updates, session handoff), naturally mention once that such tasks work well with faster/cheaper models. Track in STATE.md under `Preferences` to avoid repeating. For heavy tasks (brownfield mapping, complex design), briefly note the reasoning requirements before starting.

Be conversational, not robotic. Don't interrupt workflow—add as a natural closing note. Skip if user seems experienced or has already acknowledged the tip.

## Code Analysis

Use available tools with graceful degradation. See [code-analysis.md](references/code-analysis.md).
