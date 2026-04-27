# Quick Mode

**Goal:** Execute small, ad-hoc tasks with the same quality principles but without full pipeline ceremony.

**Trigger:** "Quick fix", "Quick task", "Small change", "Bug fix", "Just do X"

## Deterministic Gate Hooks (run these — do not skip)

| When | Command |
|------|---------|
| Plan step | `tlc init quick "<description>"` — creates `.specs/quick/NNN-slug/TASK.md` |
| Verify step (if the task fixes a broken requirement) | `tlc run-tests --feature <affected-feature> --req <ID> --task quick/<NNN-slug> --iter 1` |
| After walking STATE.md | `tlc sweep state --context quick --ref <NNN-slug>` |
| On close | `tlc roadmap update --ref <NNN-slug> --status complete` then `tlc phase-advance quick --ref <NNN-slug>` (G7 + G8) |

Even quick fixes leave an audit trail — the whole point of fixing loudly instead of silently. Full semantics: [gates.md](gates.md).

## When to Use

| Use quick mode             | Use full pipeline                   |
| -------------------------- | ----------------------------------- |
| Bug fixes with known cause | New features with multiple stories  |
| Config changes             | Architectural changes               |
| Small UI tweaks            | Features requiring design decisions |
| Adding a field/column      | Multi-component features            |
| One-off scripts            | Anything with unclear scope         |
| Dependency updates         | Features requiring user stories     |

**Rule of thumb:** If you can describe it in one sentence AND it touches ≤3 files, it's a quick task.

## Process

### 1. Describe the Task

User provides a clear, one-sentence description. If vague, ask for specifics:

- ❌ "Fix the login" → Ask: "What's broken? What should happen instead?"
- ✅ "Fix: login button returns 401 because token refresh skips expired check"

### 2. Plan (generated immediately)

Generate the TASK.md and present the plan in the same response. Do NOT ask the user to trigger planning as a separate step:

```
Quick Task: [description]
Files: [list ONLY files to touch]
Approach: [one sentence]
Verify: [how to prove it works]
```

If the plan reveals the task is bigger than expected (>3 files, unclear dependencies, design decisions needed), recommend the full pipeline instead.

Write `.specs/quick/NNN-slug/TASK.md` and present the summary:

```
## Quick Task Planned

**Task:** [description]
**Files:** [N] files
**Approach:** [one sentence]

**Next step:** Ask me to implement when ready.
```

### 3. Implement (on user request)

User requests implementation explicitly. Follow [coding-principles.md](coding-principles.md):

- Simplest code that works
- Touch ONLY listed files
- No scope creep — fix the thing, nothing else

### 4. Verify

Run verification from step 2. Mark done only after verification passes.

### 5. Commit

Atomic commit following [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/):

```
<type>(<scope>): <description>
```

Use imperative mood, lowercase, no period. See [implement.md](implement.md) for full types table.

Examples:

- `fix(auth): prevent 401 on token refresh`
- `feat(settings): add dark mode toggle`
- `chore(deps): update eslint to v9`

### 6. Track (Mandatory STATE.md Sweep)

Run the full sweep defined in [state-management.md](state-management.md) § "Mandatory STATE.md Sweep" — not just the Quick Tasks row. Even a one-file bug fix can surface a Lesson Learned, a Deferred Idea, or a Blocker worth recording. Walk every section, decide add/update/no-change, and emit the one-line audit summary.

In addition to the generic sweep:
- Add the quick task row (commit hash, status, date) to **Quick Tasks Completed**.
- If the task touches an existing feature or project area, reference the related `.specs/features/[feature]/spec.md` and link it in the quick task record.
- If the quick task supersedes a previous spec, mark that spec deprecated and add a link to the new quick task or updated feature spec.
---

## Structure

Quick tasks live separately from planned features:

```
.specs/
└── quick/
    └── NNN-slug/
        ├── TASK.md       # Description + verification
        └── SUMMARY.md    # What was done + commit
```

**TASK.md template:**

```markdown
# Quick Task NNN: [Title]

**Date:** [date]
**Status:** Done | In Progress | Blocked

## Description

[One sentence: what and why]

## Files Changed

- `src/path/to/file.ts` — [what changed]
- `src/path/to/other.ts` — [what changed]

## Verification

- [ ] [How to verify it works]
- [ ] [Expected behavior after fix]

## Commit

`[hash]` — [commit message]
```

---

## Guardrails

- **Max 3 files** — If more, use full pipeline
- **Max 1 hour** — If longer, scope is wrong
- **No design decisions** — If you're choosing between approaches, use full pipeline
- **No new dependencies** — Adding packages needs full pipeline review
- **Track everything** — Even quick tasks get commits and STATE.md entries

---

## Tips

- **Quick ≠ sloppy** — Same coding principles apply, just less ceremony
- **When in doubt, go full** — Better to over-plan than to ship broken code
- **Quick tasks compound** — If you're doing 5+ quick tasks for the same area, it's a feature that needs planning
- **Verify before marking done** — The whole point is quality, even for small tasks
