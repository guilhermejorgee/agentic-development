# Scripts Contract

Single orchestrator: **`python3 ~/.copilot/skills/tlc-spec-driven/scripts/tlc.py`**. The skill never asks the LLM to run gates "manually in its head" — every deterministic check routes through this CLI.

Define a shell alias once per session for brevity:

```bash
alias tlc='python3 ~/.copilot/skills/tlc-spec-driven/scripts/tlc.py'
```

All examples below assume the alias.

## Global flags

| Flag | Purpose |
|------|---------|
| `--root <path>` | Project root (default: `cwd`; env `TLC_PROJECT_ROOT` also honored) |
| `--json` | Emit JSON result instead of human text |

## `init` — scaffolding

| Command | Creates |
|---------|---------|
| `tlc init project [--force]` | `.specs/project/PROJECT.md`, `ROADMAP.md`, `STATE.md` |
| `tlc init feature <slug> [--title "..."]` | `.specs/features/<slug>/spec.md` + empty trace files |
| `tlc init quick "<description>"` | `.specs/quick/NNN-slug/TASK.md` (auto-incremented NNN) |

Idempotent: never overwrites existing files unless `--force` is passed to `init project`.

## `trace` — append audit entries

| Command | When |
|---------|------|
| `tlc trace context --feature <f> --phase spec\|design\|tasks --source <src> --query "..." --summary "..."` | After every sub-agent call or justified file-read cluster, BEFORE generating the artifact |
| `tlc trace test-run --feature <f> --req <ID> --task <T> --cmd "..." --status pass\|fail --iter <N>` | Only when you ran the test outside `run-tests` (e.g., inside an IDE). Prefer `run-tests` below |

Valid sources for context trace: `subagent`, `read_file`, `codenavi`, `spec-researcher`, `code-auditor`.

## `run-tests` — execute + record atomically

```
tlc run-tests --feature <f> --req <ID> --task <T> [--cmd "..."] [--iter <N>]
```

If `--cmd` is omitted, reads the first bash block from `.specs/codebase/TESTING.md`. Returns exit code 0 on pass, 10 on fail. Updates:
- `.specs/features/<f>/.trace/tests.jsonl` (append JSONL entry with status, cmd, stdout/stderr tails)
- `.specs/features/<f>/.trace/convergence.json` (per-task, per-req iteration counter)

## `sweep state` — force STATE.md walk

```
tlc sweep state --context task|feature|quick|spec --ref <id> \
     [--sections decisions,blockers,lessons,quick,deferred,todos,preferences] \
     [--result updated|no-change]
```

Appends a timestamped marker to `STATE.md`. G7 reads markers back. **Before** running this command, the LLM must have actually walked each section and written any needed updates — the sweep marker is a receipt, not the work itself.

## `roadmap update` — sync milestone status

```
tlc roadmap update --ref <slug> --status pending|in-progress|complete
```

Edits the first matching row in `ROADMAP.md` (or appends if missing). Status label is written as `✅ Complete` / `In Progress` / `Pending`.

## `gate <name>` — run one gate

```
tlc gate G1 --feature <f>
tlc gate G2 --feature <f>
tlc gate G3 --feature <f> [--all-green]
tlc gate G4 --feature <f> [--req AUTH-01 --req AUTH-02]
tlc gate G5 --feature <f> [--require-pass] [--priority P1]
tlc gate G6 --feature <f>
tlc gate G7 --context task|feature|quick --ref <id>
tlc gate G8 --ref <slug-or-feature>
```

Full gate semantics: [gates.md](gates.md).

## `phase-advance <phase>` — run a gate suite

```
tlc phase-advance specify --feature <f>
tlc phase-advance task     --feature <f> --ref <Tn>
tlc phase-advance feature  --feature <f> [--priority P1]
tlc phase-advance quick    --ref <NNN-slug>
```

Runs every gate in the suite and aggregates results. First failure sets exit code `10`. See the suites table in [gates.md](gates.md).

## File layout produced by the scripts

```
.specs/
├── project/
│   ├── PROJECT.md
│   ├── ROADMAP.md
│   └── STATE.md                              # sweep markers appended here
├── features/
│   └── <slug>/
│       ├── spec.md
│       ├── design.md                         # only if Large/Complex
│       ├── tasks.md                          # only if Large/Complex
│       ├── context.md                        # only if Discuss triggered
│       └── .trace/
│           ├── context.jsonl                 # G1 source of truth
│           ├── tests.jsonl                   # G5 source of truth
│           └── convergence.json              # G6 source of truth
└── quick/
    └── NNN-slug/
        └── TASK.md
```

## Integration with the LLM loop

The skill instructs the LLM at each transition to run `tlc phase-advance …`. If the command returns non-zero:

1. Read the aggregated report printed to stderr.
2. Apply the fix indicated by the failing gate's hints.
3. Re-run `phase-advance`. Never skip to the next phase while exit ≠ 0.
4. Never edit gate scripts to bypass a check. That is itself a workflow violation.
