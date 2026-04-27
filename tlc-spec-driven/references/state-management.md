# State Management

**Purpose:** Persistent memory across sessions - decisions, blockers, learnings.

## Deterministic Gate Hook: G7 (Sweep Audit)

STATE.md cannot drift silently. Every completion boundary (task, feature, quick task, spec) must end with:

1. **Walk every section explicitly**: Recent Decisions, Active Blockers, Lessons Learned, Quick Tasks, Deferred Ideas, Todos, Preferences. For each, decide add / update / no-change and write the changes.
2. **Record the sweep**:
   ```
   tlc sweep state --context task|feature|quick|spec --ref <id> \
        --sections decisions,blockers,lessons,quick,deferred,todos,preferences \
        --result updated|no-change
   ```
3. **G7 verifies** the marker exists, covers all required sections, and is fresh (≤ 30 min). If a downstream `phase-advance` fails on G7, re-sweep and re-run.

The sweep is a receipt for the walk — not a replacement for it. The LLM still does the thinking; the script just forces the receipt to exist. Full semantics: [gates.md](gates.md#g7--statemd-sweep-audit).

## Structure

**Output:** `.specs/project/STATE.md`

```markdown
# State

**Last Updated:** [ISO timestamp]
**Current Work:** [Feature name] - [Task identifier]

---

## Recent Decisions (Last 60 days)

### AD-[NNN]: [Decision title] ([date])

**Decision:** [What was decided]
**Reason:** [Why this choice]
**Trade-off:** [What was sacrificed]
**Impact:** [How this affects implementation]

### AD-[NNN]: [Decision title] ([date])

[Same structure]

---

## Active Blockers

### B-[NNN]: [Blocker description]

**Discovered:** [Date]
**Impact:** [Severity and scope]
**Workaround:** [Temporary solution if available]
**Resolution:** [Path to permanent fix]

---

## Lessons Learned

### L-[NNN]: [Learning description]

**Context:** [Situation that occurred]
**Problem:** [What went wrong]
**Solution:** [How it was resolved]
**Prevents:** [What this knowledge prevents in future]

---

## Quick Tasks Completed

| #   | Description              | Date   | Commit | Status  |
| --- | ------------------------ | ------ | ------ | ------- |
| 001 | [Quick task description] | [date] | [hash] | ✅ Done |

---

## Deferred Ideas

Ideas captured during work that belong in future features or phases. Prevents scope creep while preserving good ideas.

- [ ] [Idea description] — Captured during: [feature/phase]
- [ ] [Idea description] — Captured during: [feature/phase]

---

## Todos

Capture in-progress thoughts and action items that don't fit in active tasks.

- [ ] [TODO: action item]
- [ ] [TODO: action item]
```

## When to Update

`STATE.md` is a **living document**. It must be touched at every completion boundary — not only when something "feels worth recording". The following events trigger the **Mandatory STATE.md Sweep** (see next section):

| Event                            | Action                                 |
| -------------------------------- | -------------------------------------- |
| Significant architectural choice | Add AD-[NNN]                           |
| Implementation blocked           | Add B-[NNN]                            |
| Important discovery/learning     | Add L-[NNN]                            |
| Quick task completed             | Add row to Quick Tasks table           |
| Scope creep captured             | Add to Deferred Ideas                  |
| In-progress thought              | Add to Todos                           |
| Session end                      | Update "Last Updated" + "Current Work" |
| **End of each task**             | Run Mandatory STATE.md Sweep           |
| **End of feature (spec, validate, or priority group)** | Run Mandatory STATE.md Sweep |
| **End of quick task**            | Run Mandatory STATE.md Sweep           |

---

## Mandatory STATE.md Sweep

At every completion boundary listed above, the agent MUST walk through **every section** of STATE.md and explicitly decide what to add, update, or leave untouched. Skipping a section silently is a workflow violation — state a one-liner for each section, even if it's "no change".

**Sweep checklist (run top to bottom, always):**

1. **Header** — Update `Last Updated` (ISO timestamp) and `Current Work`.
2. **Recent Decisions** — Any architectural or design choice made during this work? If yes, add `AD-[NNN]`. If no, state "no new decisions".
3. **Active Blockers** — Any new blocker? Any existing blocker now resolved (move to Lessons Learned or delete)? Any blocker's workaround changed?
4. **Lessons Learned** — Did something go wrong, surprise the agent, or reveal a hidden constraint? If yes, add `L-[NNN]`. Lessons from failed convergence loops (3 iterations exhausted) MUST be recorded here.
5. **Quick Tasks Completed** — If a quick task just finished, add its row with commit hash. If this is a feature completion, state "n/a (feature work)".
6. **Deferred Ideas** — Anything noticed during work that could improve the system but is out of scope? Capture it verbatim with "Captured during: [feature/phase]". This is the ONLY legitimate home for "while I'm here" thoughts — they never go into the current task.
7. **Todos** — Loose action items surfaced during work (follow-up refactors, doc gaps, missing tests for other areas). Be specific; vague todos rot.
8. **Preferences** — If a model-guidance tip was given or the user expressed a workflow preference, record it.

**Output contract:** After the sweep, the agent states one short line per section confirming the decision — e.g., `"AD: none. B: none. L: added L-012. QT: n/a. Deferred: added 2. Todos: none. Pref: no change."` — so the user can audit the sweep at a glance.

**Hard rule:** Never skip the sweep to "save time". The sweep IS the skill's memory — without it, future specifications regress because prior context is lost.

## Size Management (Hybrid Strategy)

**Zones:**

- 🟢 <7k tokens: No action
- 🟡 7-10k tokens: Footer note "STATE.md at [X]k. Cleanup recommended."
- 🔴 >10k tokens: Active prompt "STATE.md critical ([X]k). Cleanup now?"

**Cleanup process:**

- Move decisions >60 days to STATE-ARCHIVE.md
- Keep only active blockers
- Preserve recent learnings (<60 days)

**Validation:**

- Decisions have clear rationale?
- Blockers include resolution path?
- Learnings are actionable?

---

## Preferences

Track user-facing behavioral state in STATE.md:

```markdown
## Preferences

**Model Guidance Shown:** [ISO date or "never"]
```

**Update when:**

| Event                       | Action                   |
| --------------------------- | ------------------------ |
| First model tip given       | Set date                 |
| User acknowledges/dismisses | Keep date (don't repeat) |

This prevents repetitive suggestions while maintaining natural, helpful behavior.
