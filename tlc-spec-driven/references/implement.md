# Execute

**Goal**: Implement ONE task at a time. Surgical changes. Verify. Commit. Repeat.

This is where code gets written. Every task follows the same cycle: plan → **explore** → implement → verify → commit. Exploration is built into every task via a mandatory subagent call — it is not optional.

## Deterministic Gate Hooks (run these — do not skip)

Every task must thread through `tlc.py`:

| When | Command | Enforces |
|------|---------|----------|
| **Before writing any code** — after reading spec/design/tasks | `tlc trace context --feature <f> --phase implement --task <Tn> --source subagent --summary "..."` | Pre-implementation trace recorded (G11) |
| After writing failing tests, before implementing | `tlc gate G4 --feature <f>` | Test file paths in the traceability table exist |
| Each test run (red or green) | `tlc run-tests --feature <f> --req <ID> --task <Tn> --iter <N>` | Appends to `tests.jsonl` + updates `convergence.json` |
| After iteration 3 still red | Mark Req `❌ Blocked` in traceability + add Blocker to STATE.md | G6 refuses further advance otherwise |
| After walking STATE.md sections | `tlc sweep state --context task --ref <Tn>` | Writes freshness marker G7 verifies |
| Before committing the task | `tlc phase-advance task --feature <f> --ref <Tn>` → must return 0 | **G11** + G4 + G5(require-pass) + G6 + G7(task) |
| On feature / priority-group close | `tlc roadmap update --ref <slug> --status complete` then `tlc phase-advance feature --feature <slug> [--priority P1]` | G3(all-green) + G5(all-green) + G6 + G7(feature) + G8 |

Full semantics: [gates.md](gates.md).

## Subagent Pattern for Exploration (run BEFORE writing code)

The pre-implementation exploration must use an `Explore` subagent (or `codenavi` if installed). This keeps main context lean and produces traceable, reproducible findings.

**Standard invocation for each task:**

```
findings = runSubagent(Explore, """
  Feature: <slug> — Task <Tn>: <task title>

  Explore the following before implementation:
  1. Read .specs/features/<slug>/spec.md — exact WHEN/THEN for requirements: <IDs>
  2. Read .specs/features/<slug>/design.md — architecture decisions relevant to <Tn>
  3. Read .specs/features/<slug>/tasks.md — task <Tn> "What" + "Where" + "Reuses"
  4. Read each file listed under "Files to touch" — understand existing shape
  5. Find existing patterns the implementation should follow (style, error handling, tests)

  Return: summary of findings, exact file paths to touch, patterns to reuse.
""", thoroughness="medium")

tlc trace context --feature <slug> --phase implement --task <Tn> \
  --source subagent --summary "<key findings from subagent>"
```

If `Explore` subagent is unavailable, fall back to direct `read_file` calls for each artifact and record `--source read_file`.

---

## MANDATORY: Before Starting Any Implementation

**After the subagent returns, state explicitly:**

1. **Mapped Requirements** — List the Requirement IDs from `spec.md` that this task implements. Quote the exact WHEN/THEN. **If zero requirements map, STOP** — fix the spec first.
2. **Assumptions** — What am I assuming? Any uncertainty?
3. **Files to touch** — List ONLY files this task requires (from the subagent findings).
4. **Tests** — For each mapped requirement, state the test (path + describe/it name). If not automatable, mark `⚠️ Manual-Verify-Required` with reason.
5. **Success criteria** — How will I verify the task's "Done when" checklist passes?

⚠️ **Do not proceed without stating all five explicitly. The subagent findings drive items 1–5.**

---

## Process

### 0. List Atomic Steps (MANDATORY when Tasks phase was skipped)

If there is no `tasks.md` for this feature, you MUST list atomic steps before writing any code. This is non-negotiable — it prevents the agent from losing focus and doing too many things at once.

```
## Execution Plan

1. [Step] → files: [list] → verify: [how] → commit: [message]
2. [Step] → files: [list] → verify: [how] → commit: [message]
3. [Step] → files: [list] → verify: [how] → commit: [message]
```

**Each step must be:**

- ONE deliverable (one component, one function, one endpoint, one file change)
- Independently verifiable (can prove it works before moving on)
- Independently committable (gets its own atomic git commit)

If listing steps reveals >5 steps or complex dependencies, STOP and create a formal `tasks.md` instead. The Tasks phase was wrongly skipped.

### 1. Pick Task

From tasks.md (if exists) or from the execution plan above. User specifies ("implement T3") or suggest next available.

### 2. Verify Dependencies

If tasks.md exists, check dependencies. If using inline plan, follow the order listed.

❌ If blocked: "T3 depends on T2 which isn't done. Should I do T2 first?"

### 3. State Implementation Plan

Before writing code:

```
Files: [list]
Approach: [brief description]
Success: [how to verify]
```

### 4. Implement

- Follow "What" and "Where" exactly
- Reference "Reuses" for patterns
- Apply [coding-principles.md](coding-principles.md):
  - Simplest code that works
  - Touch ONLY listed files
  - No scope creep

### 5. Verify "Done When"

Check all criteria before marking done.

### 5.5. Spec Conformance Check (MANDATORY)

Before moving on, validate the task against the spec — not just its own "Done when". This is where `spec.md` is enforced as source of truth.

1. **Run the mapped tests.** For every Requirement ID listed in Pre-Implementation, execute the test identified in step 4.
2. **Update the traceability table** in `spec.md` for each mapped requirement:
   - Test passes → `✅ Verified` (record timestamp in `Last Run`)
   - Test fails → `Failing` (record timestamp)
   - No automated test possible → `⚠️ Manual-Verify-Required`
3. **Update Success Criteria** in `spec.md` for any criterion whose verification was covered by this task.
4. **If any mapped requirement is `Failing`, enter the Convergence Loop (step 5.6) before committing.** Do not commit red tests into the main branch under the guise of "partial progress".

### 5.6. Convergence Loop (Ralph Loop — per task)

When a mapped requirement is `Failing` after step 5.5, iterate:

```
LOOP (max 3 iterations):
  1. Diagnose — Read the failing test output. Identify the exact assertion that failed and the reason.
  2. Re-read the WHEN/THEN — Is the implementation actually matching the spec's intent? If the spec is wrong, STOP the loop and escalate to the user to amend spec.md.
  3. Fix — Apply the smallest change that addresses the root cause. Stay within the task's declared file scope. If the fix requires files outside scope, STOP and surface the scope violation.
  4. Re-run mapped tests.
  5. All green? → Exit loop. Update traceability to `✅ Verified`. Proceed to step 6.
  6. Still red? → Increment iteration counter and continue.

After 3 iterations still red:
  - Mark requirement `❌ Blocked` in traceability table.
  - Append entry to STATE.md under "Blockers" with: requirement ID, failing test, iterations attempted, last error, hypothesis.
  - Surface to user with concrete ask (more context, spec change, external dep, etc.). Do NOT silently continue to the next task.
```

**Hard rules inside the loop:**
- Never modify the test to make it pass unless the test itself is wrong (and then the test change is its own justification documented in the commit).
- Never weaken a WHEN/THEN requirement without user approval.
- Never mark a requirement `✅ Verified` without a green test run.
- The loop is the task's responsibility — don't defer failures to a later "cleanup task".

### 6. Self-Check

Ask: "Would senior engineer flag this as overcomplicated?"

- Yes → Simplify before continuing
- No → Proceed to git commit

### 7. Atomic Git Commit

Each task gets its own commit immediately after verification. Never batch multiple tasks into one commit.

**Format ([Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)):**

```
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

**Types:**

| Type       | When to use                                             |
| ---------- | ------------------------------------------------------- |
| `feat`     | New feature or capability                               |
| `fix`      | Bug fix                                                 |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `docs`     | Documentation only                                      |
| `test`     | Adding or correcting tests                              |
| `style`    | Formatting, missing semicolons, etc. (no code change)   |
| `perf`     | Performance improvement                                 |
| `build`    | Build system or external dependencies                   |
| `ci`       | CI configuration files and scripts                      |
| `chore`    | Maintenance tasks that don't modify src or test files   |

**Scope:** Feature name or module area, lowercase, e.g., `auth`, `cart`, `api`

**Description rules:**

- Imperative mood ("add", not "added" or "adds")
- Lowercase first letter
- No period at the end
- Complete the sentence: "If applied, this commit will _[your description]_"

**Breaking changes:** Append `!` after type/scope AND add `BREAKING CHANGE:` footer:

```
feat(api)!: change authentication endpoint response format

BREAKING CHANGE: login endpoint now returns JWT in body instead of cookie
```

**Examples:**

```
feat(auth): add email validation to login form
```

```
fix(cart): prevent negative quantity on item decrement
```

```
refactor(api): extract token refresh logic into service

Move token refresh from inline handler to dedicated AuthTokenService
for reuse across multiple endpoints.
```

**Rules:**

- One task = one commit
- Description references what was DONE, not what was planned
- Include only files listed in the task — never sneak in "while I'm here" changes
- If tests are part of the task, include them in the same commit

### 8. Scope Guardrail

During implementation, you will notice things that could be improved, refactored, or added. **Do not act on them.** Instead:

- If it's a bug: note it in STATE.md as a blocker or use quick mode
- If it's an improvement: note it in STATE.md under "Deferred Ideas" or "Lessons Learned"
- If it's related to the current task: only include it if it's in the "Done when" criteria

**The heuristic:** "Is this in my task definition?" If no, don't touch it.

### 9. Update Task Status & Traceability

- Mark task complete in `tasks.md`.
- Confirm every mapped Requirement ID is `✅ Verified`, `⚠️ Manual-Verify-Required`, or `❌ Blocked` in `spec.md`. A completed task with requirements still in `Implementing` or `Failing` is a bug in the workflow — do not proceed.
- If any Success Criterion in `spec.md` was covered by this task, update its Status.

### 10. Priority-Group Convergence Gate

After completing the LAST task of a priority group (P1, P2, or P3), before moving to the next group or declaring the feature done:

1. Run ALL tests mapped to that priority group's requirements (not just the last task's).
2. All requirements in the group must be `✅ Verified` or `⚠️ Manual-Verify-Required`.
3. If any are `Failing` or `❌ Blocked`, trigger [validate.md](validate.md) Feature-Level Convergence Loop (max 3 iterations at feature scope).
4. Only declare the group complete when the gate passes. Update `ROADMAP.md` and `STATE.md` accordingly.

**P1 gate is mandatory for MVP sign-off.** P2/P3 gates follow the same rule when those groups are scoped for delivery.

### 11. Mandatory STATE.md Sweep

After EVERY task completion (not only at priority-group boundaries), run the full sweep defined in [state-management.md](state-management.md) § "Mandatory STATE.md Sweep". Walk every section, decide add/update/no-change, and report the one-line audit summary. Skipping the sweep to "save a step" is a workflow violation — the sweep is how future specifications keep context.

---

## Execution Template

```markdown
## Implementing T[X]: [Task Title]

**Reading**: task definition from tasks.md
**Dependencies**: [All done? ✅ | Blocked by: TY]

### Pre-Implementation (MANDATORY)

- **Mapped Requirements**:
  - `[FEAT]-01` — WHEN [event] THEN system SHALL [behavior]
  - `[FEAT]-02` — WHEN [event] THEN system SHALL [behavior]
- **Assumptions**: [state explicitly]
- **Files to touch**: [list ONLY these]
- **Tests**:
  - `[FEAT]-01` → `tests/feat/x.spec.ts` → "should [behavior]"
  - `[FEAT]-02` → new test in `tests/feat/x.spec.ts`
- **Success criteria**: [how to verify the task itself]

### Implementation

[Do the work]

### Verification

- [x] Done when criterion 1
- [x] Done when criterion 2
- [x] No unnecessary changes made
- [x] Matches existing patterns

### Spec Conformance

| Requirement | Test                          | Result     |
| ----------- | ----------------------------- | ---------- |
| [FEAT]-01   | `tests/feat/x.spec.ts:42`     | ✅ Pass    |
| [FEAT]-02   | `tests/feat/x.spec.ts:78`     | ✅ Pass    |

**Convergence iterations used**: 0 / 3

**Status**: ✅ Complete | ❌ Blocked | ⚠️ Partial
```

---

## Tips

- **One task at a time** — Focus prevents errors
- **Spec is the contract** — No task starts without mapped Requirement IDs; no task ends without green tests for them
- **Ralph loop, not ralph spiral** — Max 3 convergence iterations. If you can't converge, the issue is bigger than code: escalate
- **Never silently skip a requirement** — Every status is explicit: `✅ Verified`, `⚠️ Manual-Verify-Required`, or `❌ Blocked`
- **Tools matter** — Wrong MCP = wrong approach
- **Reuses save tokens** — Copy patterns, don't reinvent
- **Check before commit** — Verify all criteria AND spec conformance, then commit
- **Stay surgical** — Touch only what's necessary
- **Commit per task** — Clean git history enables bisect and rollback
- **Never "while I'm here"** — Scope creep during implementation is the #1 quality killer
- **Learn from mistakes** — If something goes wrong, add a Lesson Learned to STATE.md
