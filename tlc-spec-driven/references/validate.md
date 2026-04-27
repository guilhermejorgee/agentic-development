# Execute: Validate & Verify

**Goal**: Verify implementation meets spec AND coding principles. This is NOT a separate phase — verification is part of every task's completion within Execute.

## Deterministic Gate Hook: Feature-Level Close

A feature or priority group is not complete until `tlc phase-advance feature --feature <slug> [--priority P1]` returns exit 0. That suite runs:

- **G3 `--all-green`** — every Req ID in the traceability table is `✅ Verified` or `⚠️ Manual-Verify-Required`
- **G5 `--require-pass`** (scoped by `--priority` if given) — latest `tests.jsonl` entry per Req is `pass` and fresh w.r.t. spec.md
- **G6** — no convergence-budget violations
- **G7 (feature)** — STATE.md sweep recorded for this feature
- **G8** — ROADMAP.md shows the feature complete

If the suite fails, the feature is not done — regardless of what the traceability table claims. Fix, re-run. Full semantics: [gates.md](gates.md).

**Two levels of verification:**

1. **Per-task verification (always):** After implementing each task, verify its "Done when" criteria before committing. This is mandatory and automatic.

2. **Feature-level validation (on completion or on demand):** After all tasks for a feature (or priority group) are done, run a comprehensive validation. Includes acceptance criteria check, code quality review, and optionally interactive UAT.

**Interactive UAT is triggered when:** The feature has complex user-facing behavior where human judgment matters (UI flows, interaction patterns, visual design). For backend-only or infrastructure work, automated checks are sufficient.

**Trigger for explicit validation:** "Validate", "verify work", "UAT", "test with me", "walk me through it"

---

## Process

### 1. Check Completed Tasks

Go through tasks.md:

- [ ] All tasks marked done?
- [ ] Any blocked or partial?

### 2. Verify Acceptance Criteria

For each user story in spec.md:

```markdown
### P1: [Story Title]

**Acceptance Criteria**:

1. WHEN [X] THEN [Y] → [PASS/FAIL]
2. WHEN [X] THEN [Y] → [PASS/FAIL]
```

### 3. Check Edge Cases

From spec.md edge cases:

- [ ] [Edge case 1] handled correctly
- [ ] [Edge case 2] handled correctly

### 4. Run Tests (if applicable)

```bash
# project test command
```

### 5. Code Quality Check (MANDATORY)

For each changed file, verify against [coding-principles.md](coding-principles.md):

| Check                                | Pass? |
| ------------------------------------ | ----- |
| No features beyond what was asked    |       |
| No abstractions for single-use code  |       |
| No unnecessary "flexibility" added   |       |
| Only touched files required for task |       |
| Didn't "improve" unrelated code      |       |
| Matches existing patterns/style      |       |
| Would senior engineer approve?       |       |

❌ Any "No"? → Fix before marking complete.

### 6. Interactive UAT (if user-facing feature)

For each testable deliverable, present one test at a time:

```
Test [N]: [Test Name]

Expected: [What should happen — specific and observable]

→ Does this work? Describe what you see.
```

Wait for user response:

| User says                      | Interpret as            |
| ------------------------------ | ----------------------- |
| "yes", "pass", "works", "next" | ✅ Pass                 |
| "skip", "can't test", "n/a"    | ⏭️ Skip                 |
| Anything else                  | ❌ Issue — log verbatim |

**Severity inference (never ask the user for severity):**

| User description contains               | Inferred severity |
| --------------------------------------- | ----------------- |
| crash, error, exception, fails, broken  | Blocker           |
| doesn't work, wrong, missing, can't     | Major             |
| slow, weird, off, minor, small          | Minor             |
| color, font, spacing, alignment, visual | Cosmetic          |
| (unclear)                               | Major (default)   |

### 7. Generate Fix Plans (if issues found)

For each issue found during UAT:

1. **Diagnose** — Analyze the codebase to find root cause
2. **Create fix task** — Write a task definition with:
   - What: The specific fix
   - Where: File paths
   - Verify: How to prove the fix works
   - Done when: Acceptance criteria for the fix
3. **Present fix plan** — Show all fix tasks to user for approval

Fix tasks follow the same format as regular tasks and can be executed with the implement phase.

**Guardrail:** Maximum 3 diagnostic iterations per issue. If root cause isn't found after 3 attempts, flag for human investigation.

### 7.5. Feature-Level Convergence Loop (Ralph Loop — per priority group)

Per-task convergence (see [implement.md](implement.md) §5.6) catches failures on individual requirements. This loop catches **integration-level failures** that only appear when the full priority group is wired together.

**Trigger:** Run after the last task of a priority group (P1, P2, or P3), or on explicit user request ("validate", "verify work").

```
LOOP (max 3 iterations at feature scope):
  1. Run ALL tests mapped to the priority group's requirements.
  2. Run Success Criteria checks for that group.
  3. Any Failing? →
     a. Diagnose the failure. Is it a single requirement or a cross-requirement integration issue?
     b. Create fix task(s) as in step 7 above.
     c. Execute the fix task(s) via implement.md (each fix task has its own inner 3-iteration loop).
     d. Return to step 1 of this outer loop.
  4. All green (or explicitly Manual-Verify-Required with user sign-off)? → Exit loop. Gate passes.

After 3 iterations still red at feature scope:
  - Mark the priority group as ❌ Blocked in ROADMAP.md.
  - Record blockers in STATE.md with requirement IDs, failing tests, attempted fixes, and hypothesis.
  - Surface to user with a concrete diagnosis and proposed path forward (spec change? design revision? external blocker?).
  - Do NOT declare the feature or group complete.
```

**Gate rule:** A priority group is complete only when every mapped Requirement ID and every Success Criterion for that group is `✅ Verified` or `⚠️ Manual-Verify-Required` (with user approval for UAT items). No exceptions.

### 8. Report

### 9. Mandatory STATE.md Sweep

Before closing the validation phase, run the full sweep defined in [state-management.md](state-management.md) § "Mandatory STATE.md Sweep". This is the richest moment for state capture — UAT surfaces lessons, blockers, and deferred ideas that would otherwise be lost. Walk every section, decide add/update/no-change, and emit the one-line audit summary.

Special attention during feature validation:
- **Lessons Learned** — Every `❌ Blocked` requirement (3 iterations exhausted) MUST produce an `L-[NNN]` entry describing the obstacle and hypothesis.
- **Deferred Ideas** — UAT often reveals "it would be nice if" observations from the user. Capture them verbatim.
- **Active Blockers** — Any unresolved issue at validation end becomes a `B-[NNN]` with a clear resolution path.

---

## Validation Report Template

```markdown
# [Feature] Validation

**Date**: [YYYY-MM-DD]
**Spec**: `.specs/features/[feature]/spec.md`

---

## Task Completion

| Task | Status     | Notes   |
| ---- | ---------- | ------- |
| T1   | ✅ Done    | -       |
| T2   | ✅ Done    | -       |
| T3   | ⚠️ Partial | [Issue] |

---

## User Story Validation

### P1: [Story Title] ⭐ MVP

| Criterion     | Result  |
| ------------- | ------- |
| WHEN X THEN Y | ✅ PASS |
| WHEN A THEN B | ✅ PASS |

**Status**: ✅ P1 Complete

### P2: [Story Title]

| Criterion     | Result             |
| ------------- | ------------------ |
| WHEN X THEN Y | ❌ FAIL - [reason] |

**Status**: ⚠️ P2 Issues

---

## Interactive UAT Results (if performed)

| #   | Test        | Result   | Details                                         |
| --- | ----------- | -------- | ----------------------------------------------- |
| 1   | [Test name] | ✅ Pass  | -                                               |
| 2   | [Test name] | ❌ Issue | [Verbatim user response] — Severity: [inferred] |
| 3   | [Test name] | ⏭️ Skip  | [Reason]                                        |

---

## Code Quality

| Principle        | Status |
| ---------------- | ------ |
| Minimum code     | ✅     |
| Surgical changes | ✅     |
| No scope creep   | ✅     |
| Matches patterns | ✅     |

---

## Edge Cases

- [x] Edge case 1: Handled correctly
- [ ] Edge case 2: NOT handled - needs fix

---

## Tests

- **Ran**: [test command]
- **Result**: [X] passed, [Y] failed
- **Failures**: [list]

---

## Fix Plans (if issues found)

### Fix 1: [Issue description]

- **Root cause**: [What's actually wrong]
- **Fix task**: [Task definition]
- **Priority**: [Blocker/Major/Minor/Cosmetic]

---

## Requirement Traceability Update

Update `spec.md` requirement statuses and `Last Run` timestamp:

| Requirement | Test Reference                | Previous Status | New Status                  | Iterations |
| ----------- | ----------------------------- | --------------- | --------------------------- | ---------- |
| [FEAT]-01   | `tests/feat/x.spec.ts:42`     | Implementing    | ✅ Verified                 | 0 / 3      |
| [FEAT]-02   | `tests/feat/x.spec.ts:78`     | Failing         | ✅ Verified (after fix)     | 2 / 3      |
| [FEAT]-03   | ⚠️ Manual-Verify-Required     | Pending         | ⚠️ Manual-Verify-Required   | -          |
| [FEAT]-04   | `tests/feat/x.spec.ts:120`    | Failing         | ❌ Blocked                  | 3 / 3      |

---

## Success Criteria Update

| # | Criterion                             | Verification                  | Status      |
| - | ------------------------------------- | ----------------------------- | ----------- |
| 1 | User completes X in < 2 minutes       | `tests/perf/x-flow.spec.ts`   | ✅ Verified |
| 2 | Zero errors in Y scenario             | `tests/integration/y.spec.ts` | ✅ Verified |
| 3 | UI matches approved mockup            | UAT                           | ⚠️ Pending user sign-off |

---

## Summary

**Overall**: ✅ Ready | ⚠️ Issues | ❌ Not Ready

**What works**: [List]

**Issues found**: [Issue 1: How to fix]

**Next steps**: [Action]
```

---

## Tips

- **P1 first** — MVP must work before P2/P3
- **WHEN/THEN = Test** — Each criterion is a test case
- **Be specific** — "Doesn't work" isn't helpful
- **Recommend fixes** — Don't just report problems, create fix tasks
- **Quality check is mandatory** — Not optional
- **Infer severity** — Never ask the user "how bad is this?"
- **Max 3 diagnostic iterations** — Prevents infinite investigation loops
- **Update traceability** — Every verified requirement updates spec.md status
