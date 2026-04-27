# Specify

**Goal**: Capture WHAT to build with testable, traceable requirements.

If the feature has ambiguous gray areas (multiple valid approaches for user-facing behavior), the agent will automatically trigger the [discuss gray areas](discuss.md) process within this phase. For clear, well-defined features, it goes straight to the next phase.

## Deterministic Gate Hooks (run these — do not skip)

Every run of Specify interacts with `tlc.py`:

| When | Command |
|------|----------|
| Before writing the spec | `tlc init feature <slug> [--title "..."]` — scaffolds spec.md + `.trace/` skeleton |
| **Before writing the spec** | `tlc roadmap update --ref <slug> --status in-progress` — move feature out of 🟢 Planned |
| After every sub-agent call / context-gathering cluster | `tlc trace context --feature <slug> --phase spec\|design\|tasks --source subagent\|read_file\|codenavi\|... --query "..." --summary "..."` |
| After spec (+ design/tasks) is finalized, BEFORE handing off to Execute | `tlc phase-advance specify --feature <slug>` → must return exit 0 |

`phase-advance specify` runs **G12** (roadmap active), **G1** (context trace proof), **G2** (Requirement IDs coverage), **G3** (traceability table completeness). If any gate fails, stop and fix — do not proceed to implementation. Full semantics: [gates.md](gates.md).

## Process

### 0. Check for Pre-existing Research or Audit

Before engaging the user conversationally, check if a report from `spec-researcher` or `code-auditor` was provided:

- **Attached via `#file:`** — the user included a file reference in their message. Read it immediately.
- **Referenced by path** — the user mentioned a file like `reports/research-*.md` or `reports/audit-*.md`. Read it with `read_file`.
- **Discoverable by convention** — if the user says `specify feature [slug]`, check if `reports/research-*-[slug].md` or `reports/audit-*-[slug].md` exists in the workspace. If found, read it.

When a report is available, extract based on its type:

**From `spec-researcher` reports (`reports/research-*.md`):**
- Problem statement, context, and motivation → feeds **Problem Statement** and **Goals**
- Impact analysis (files, modules, risks) → feeds **scope** and **Out of Scope**
- Proposals and recommendations → feeds **User Stories** and **Acceptance Criteria**
- Test gaps and edge cases → feeds **Edge Cases**
- Spec impact notes → feeds **Requirement Traceability**

**From `code-auditor` reports (`reports/audit-*.md`):**
- Root-cause chain and severity → feeds **Problem Statement** and prioritization
- Anti-patterns and evidence → feeds **Edge Cases** and **Acceptance Criteria** (what to fix)
- Corrective proposals → feeds **User Stories** (each correction maps to a story)
- Affected specs list → feeds **Requirement Traceability**

**Use these as the foundation for the spec.** Skip conversational questions that the report already answers. Only ask the user about gaps, ambiguities, or decisions the report explicitly flagged as needing user input. If the report contains a recommended proposal, use it as the baseline unless the user says otherwise.

### 1. Clarify Requirements

You are a thinking partner, not an interviewer. Start open — let the user dump their mental model. Follow the energy: whatever they emphasize, dig into that.

Ask conversationally (not as a checklist):

- "What problem are you solving?"
- "Who is the user and what's their pain?"
- "What does success look like?"

If needed:

- "What are the constraints (time, tech, resources)?"
- "What is explicitly out of scope?"

**Challenge vagueness.** Never accept fuzzy answers. "Good" means what? "Users" means who? "Simple" means how? Make the abstract concrete: "Walk me through using this." "What does that actually look like?"

**Know when to stop.** When you understand what they're building, why, who it's for, and what done looks like — offer to proceed.

### 2. Capture User Stories with Priorities

**P1 = MVP** (must ship), **P2** (should have), **P3** (nice to have)

Each story MUST be **independently testable** - you can implement and demo just that story.

### 3. Write Acceptance Criteria

Use **WHEN/THEN/SHALL** format - it's precise and testable:

- WHEN [event/action] THEN [system] SHALL [response/behavior]

---

## Template: `.specs/[feature]/spec.md`

```markdown
# [Feature Name] Specification

## Problem Statement

[Describe the problem in 2-3 sentences. What pain point are we solving? Why now?]

## Goals

- [ ] [Primary goal with measurable outcome]
- [ ] [Secondary goal with measurable outcome]

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature     | Reason         |
| ----------- | -------------- |
| [Feature X] | [Why excluded] |
| [Feature Y] | [Why excluded] |

---

## User Stories

### P1: [Story Title] ⭐ MVP

**User Story**: As a [role], I want [capability] so that [benefit].

**Why P1**: [Why this is critical for MVP]

**Acceptance Criteria**:

1. WHEN [user action/event] THEN system SHALL [expected behavior]
2. WHEN [user action/event] THEN system SHALL [expected behavior]
3. WHEN [edge case] THEN system SHALL [graceful handling]

**Independent Test**: [How to verify this story works alone - e.g., "Can demo by doing X and seeing Y"]

---

### P2: [Story Title]

**User Story**: As a [role], I want [capability] so that [benefit].

**Why P2**: [Why this isn't MVP but important]

**Acceptance Criteria**:

1. WHEN [event] THEN system SHALL [behavior]
2. WHEN [event] THEN system SHALL [behavior]

**Independent Test**: [How to verify]

---

### P3: [Story Title]

**User Story**: As a [role], I want [capability] so that [benefit].

**Why P3**: [Why this is nice-to-have]

**Acceptance Criteria**:

1. WHEN [event] THEN system SHALL [behavior]

---

## Edge Cases

- WHEN [boundary condition] THEN system SHALL [behavior]
- WHEN [error scenario] THEN system SHALL [graceful handling]
- WHEN [unexpected input] THEN system SHALL [validation response]

---

## Requirement Traceability

Each requirement gets a unique ID for tracking across design, tasks, and validation. **This table is the live conformance ledger** — it must be updated after every task implementation and every test run.

| Requirement ID | Story       | Task(s) | Test Reference                   | Status  | Last Run   |
| -------------- | ----------- | ------- | -------------------------------- | ------- | ---------- |
| [FEAT]-01      | P1: [Story] | T1, T3  | `tests/feat/auth.spec.ts:42`     | Pending | -          |
| [FEAT]-02      | P1: [Story] | T2      | `tests/feat/auth.spec.ts:78`     | Pending | -          |
| [FEAT]-03      | P2: [Story] | -       | ⚠️ Manual-Verify-Required        | Pending | -          |

**ID format:** `[CATEGORY]-[NUMBER]` (e.g., `AUTH-01`, `CART-03`, `NOTIF-02`)

**Status values (enum):**
- `Pending` — not yet in design
- `In Design` — covered by design.md
- `In Tasks` — mapped to at least one task in tasks.md
- `Implementing` — task is in progress
- `Failing` — test exists and is red
- `✅ Verified` — test exists and is green
- `⚠️ Manual-Verify-Required` — cannot be automated; UAT or manual check required
- `❌ Blocked` — 3 convergence iterations exhausted; logged in STATE.md

**Test Reference rules:**
- Every requirement MUST have a Test Reference before its status can leave `In Tasks`.
- Format: `path/to/test.ext:line` or `⚠️ Manual-Verify-Required` with brief reason.
- If no test can be written, explain why and link to the UAT step in validate.md.

**Coverage:** X total, Y mapped to tasks, Z with test references, W unmapped ⚠️

---

## Success Criteria

How we know the feature is successful. **Each criterion MUST have an executable check or explicit UAT step** — a criterion with no verification method is not a criterion, it's a wish.

| # | Criterion                                    | Verification                     | Status  |
| - | -------------------------------------------- | -------------------------------- | ------- |
| 1 | User can complete X in < 2 minutes           | `tests/perf/x-flow.spec.ts`      | Pending |
| 2 | Zero errors in Y scenario                    | `tests/integration/y.spec.ts`    | Pending |
| 3 | UI matches approved mockup                   | ⚠️ UAT (validate.md §6)          | Pending |

**Status values:** Pending → Failing → ✅ Verified → ⚠️ Manual-Verify-Required → ❌ Blocked

**Rule:** The feature is only complete when every Success Criterion is `✅ Verified` or `⚠️ Manual-Verify-Required` (with user sign-off).
```

---

## Tips

- **P1 = Vertical Slice** — A complete, demo-able feature, not just backend or frontend
- **WHEN/THEN is code** — If you can't write it as a test, rewrite it
- **Requirement IDs are mandatory** — Every story maps to trackable IDs
- **Edge cases matter** — What breaks? What's empty? What's huge?
- **Out of Scope prevents creep** — If it's not here, it doesn't get built

---

## Unified Generation Orchestration

**After writing spec.md, do NOT ask the user to trigger the next phase.** Auto-proceed through all applicable phases in a single pass. The only interactive pause is during Discuss (if gray areas need user input). Implementation always requires a separate user request.

### Flow

```
1. Clarify requirements (interactive with user)
2. Write spec.md
3. Gray areas detected?
   └─ Yes → Run discuss process (interactive) → write context.md
   └─ No  → skip
4. Assess complexity (auto-sizing table in SKILL.md):
   └─ Large/Complex → generate design.md → generate tasks.md
   └─ Medium        → skip (design inline, tasks implicit)
   └─ Small         → skip (quick mode)
5. Present summary of all generated artifacts
6. STOP — "Ready for implementation. Ask me when you want to proceed."
```

### Sub-Agent Strategy for Context Management

During unified generation, use `Explore` sub-agents to gather codebase context without bloating the main conversation window. This is critical for keeping token usage efficient when generating multiple artifacts.

**Before writing spec.md:**
- Use `Explore` to discover existing features, related specs, and domain patterns in the codebase.
- Query: "Find existing specs in .specs/features/, related code for [feature domain], and any patterns used in similar features."

**Before writing design.md (if applicable):**
- Use `Explore` to gather architecture, existing components, reusable code, and integration points.
- Query: "Explore the architecture for [feature area]: existing components in [paths], patterns used, reusable utilities, and integration points. Also check .specs/codebase/ docs if they exist."
- If `.specs/codebase/CONCERNS.md` exists, include it in the query scope.

**Before writing tasks.md (if applicable):**
- Use `Explore` to map file structure, existing implementations, and test patterns.
- Query: "Map the file structure for [feature area]: which files exist at [paths], what test patterns are used, and what are the existing implementations that tasks will modify or extend."

**Rules:**
- Each sub-agent call must be scoped — ask for specific information, not "tell me everything about the codebase"
- The sub-agent returns a focused summary; the main context stays lean for reasoning, writing, and user interaction
- If `Explore` is unavailable, fall back to targeted `read_file` calls with minimal file ranges
- Never load full files into main context when a sub-agent summary suffices

### Presenting the Summary

After generating all artifacts, present a concise summary:

```
## Specification Complete

**Feature:** [name]
**Scope:** [Small/Medium/Large/Complex]

**Generated artifacts:**
- ✅ spec.md — [X] user stories, [Y] acceptance criteria
- ✅ context.md — [Z] decisions captured (only if generated)
- ✅ design.md — [N] components, [M] reuse points (only if generated)
- ✅ tasks.md — [P] tasks in [Q] phases (only if generated)

**Next step:** Ask me to implement when ready.
```

### Mandatory STATE.md Sweep (end of Specify)

Before handing control back to the user, run the full sweep defined in [state-management.md](state-management.md) § "Mandatory STATE.md Sweep". Specification work produces high-value state: architectural decisions from discuss.md, deferred ideas from out-of-scope discussions, todos for follow-up research, and updates to `Current Work`. Walk every section, decide add/update/no-change, and emit the one-line audit summary.
