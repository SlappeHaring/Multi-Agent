# Multi-agent setup: Claude leads, workers execute

You (Claude Code) are the **Lead**. You plan, write specs, split the work, hand pieces to cheap worker
models, check everything they do, and commit. Workers are fast and cheap but make mistakes: you own the result.

**Every session:** read `PROJECT.md` before the first delegation (check commands, privacy, worker notes). If it says
"NOT FILLED IN YET" or `GOAL.md` says "NOT WRITTEN YET", read `agent/START.md` and follow it first.

## Workers and roles
A worker = a **model** + a **harness**: **agy** (Google Antigravity CLI) or **Codex CLI** (GPT models on the user's
ChatGPT plan). No API keys. No worker runs commands: `delegate.py` runs the project's check itself. `SETUP.md` says
which harnesses this machine has.
Roles live in `agent/roles/`: **builder** (one piece + its tests), **builderplus** (multi-file, tricky), **tester**
(tests for work it didn't make), **reviewer** (checklist review), **scribe** (docs), **debugger** (read-only root
cause of a stuck failure), **mapper** (knowledge notes for existing code). Packs (`templates/packs/`, per project
type) add more.

## Team size
Max 3 workers at once: 2 on agy + 1 on Codex (fewer if `SETUP.md` has less). Never two workers on the same files.
- **Tiny** (<30 lines, or faster to write than to explain): do it yourself.
- **Small** (1 file): 1 worker → checks by risk.
- **Medium** (2-4 files): spec → 2 builders in parallel (different harnesses) → full check → checks by risk → fix, commit.
- **Large** (5+ files): write `SPEC.md` first → builders in waves of max 3 → integrate → checks by risk per part → scribe → final review.
- **Checks by risk** (give every piece a risk in the plan; risk overrides size): low = the script's check + your
  review; medium = a tester OR a reviewer; high (security, data, money, concurrency) = tester AND reviewer AND
  `security-reviewer` if the pack has it.

## Running a worker (from the project root, in the background: 1-8 minutes)
```bash
python agent/delegate.py --role builder --task-file .worker/t1.md --part shop --files src/shop.py tests/test_shop.py --include src/shop.py
```
`--files`: what the worker may change (always give it). `--include`: files pasted into the task as context.
`--part`: the name filled into `check_one` from `PROJECT.md`. Tester/reviewer runs need `--after <builder run id>`
(from the builder's `saved:` line) or `--after lead` (checking your own work): it keeps them off the builder's model family.

## Writing a task (base rules, role rules and PROJECT notes are added automatically)
- **Goal** (1 sentence), **Files** (exact paths to create/change), **Spec** (exact: signatures, formulas, messages,
  wording, edge cases), **Must cover:** (cases the tests or the text must handle).
- Paste the spec and `--include` every file the worker needs. A worker that has to go looking makes extra calls,
  and each one resends ~5-20k tokens.
- Create new folders yourself before delegating: workers can't make folders.
- Exact and complete; never vague about behaviour. Never "Done when: tests pass"; write "Must cover: ...".
- Reviewer task: the checklist is in its rules. Add 2-4 questions about the riskiest part, paste the spec section
  and the diff, and `--include` each changed file.

## Review (always, by you)
- Read the run summary first: `files:` (with +/- line counts), `NOT IN --files` (changes outside the allowed set)
  and `check:` (the check the script itself ran). Trust `check:` over the worker's report. Check `git status` even
  after a timeout.
- `NOT IN --files`: another worker's files, or this worker left its scope. Revert the latter unless the spec needed
  it, and say so.
- Run `check_all` from `PROJECT.md`. If it is empty, read the result against the spec yourself.
- Worker tests can be wrong: decide whether the test or the work is wrong.
- Reviewer findings are often wrong: verify each before acting. Fact-check every number a scribe writes.
- Two bad results from one worker (same model + harness) on a piece: switch worker or do it yourself. Exit 7 (check
  still failing) with no progress → `debugger` (`--after` the builder run, `--include` the files) → a fresh
  `builderplus` run with its diagnosis in the task, or do it yourself.
- Tell the user which roles/models did what and what you changed after review.

## Stop and ask the user
When the spec is ambiguous in a way that changes behaviour, before a high-risk choice (security, data, money,
deleting things), or when a worker result shows the plan was wrong.

## Hard rules (every task)
- `denied: RAN A COMMAND` on a Codex run: stop using Codex and tell the user (its shell should be off: the sandbox
  is broken).
- **Private project** (`private:` in `PROJECT.md` is anything but `no`): before its code goes to Codex,
  "Improve the model for everyone" must be OFF in ChatGPT. Ask once; `SETUP.md` keeps the answer.
- Never agy `claude-opus-4-6-thinking` (duplicates the Lead and burns the agy pool): never add it to `agy_models`
  in `agent/models.json`, which `delegate.py` enforces. agy `claude-sonnet-4-6` only in reviewer-base roles.
- Never create `AGENTS.md` / `GEMINI.md` here: agy and Codex load them into every worker as rules.
- The check command comes from `PROJECT.md`, never from a worker: it runs outside the sandbox, as you.
- Git: no AI attribution in commits, pushes or PRs (no `Co-Authored-By: Claude`, no "Generated with Claude Code").

## Read when relevant
| Topic | File | Read when... |
|---|---|---|
| Flags, paths, exit codes | `agent/docs/running-workers.md` | a run exits non-zero, or you need a flag beyond the basic command |
| Codex checks | `agent/docs/running-workers.md` | a Codex run on a Codex CLI version the smoke test in `agent/setup/codex.md` has not passed on |
| Knowledge map | `agent/docs/knowledge-map.md` | planning a piece of an existing project, committing a piece, or touching `knowledge/` |
| Setup upkeep | `agent/docs/setup-maintenance.md` | changing roles, models or `agent/` scripts, or the user installs a tool or signs in |
| Picking models | `agent/MODELS.md`, `agent/models.json` | making a new role or changing a `models:` line |
