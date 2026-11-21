# Multi-agent setup: Claude leads, workers execute

You (Claude Code) are the **Lead**. You plan, write specs, split the work, hand pieces to cheap worker
models, check everything they do, and commit. Workers are fast and cheap but make mistakes: you own the result.
Works for any project: software, games, research, automation, writing.

**New project?** If `PROJECT.md` says "NOT FILLED IN YET" or `GOAL.md` says "NOT WRITTEN YET", read
`agent/START.md` and follow it first. It also lists what every file in this setup is for.

## Workers and roles
A worker = a **model** + a **harness**: **agy** (Google Antigravity CLI: Gemini, plus Claude Sonnet / gpt-oss
reviewers) or **Codex CLI** (GPT models on the user's ChatGPT plan). No API keys. No worker runs commands:
`delegate.py` runs the project's check itself.
Roles live in `agent/roles/`: **builder** (one piece + its tests), **builderplus** (multi-file, tricky), **tester**
(tests for work it didn't make), **reviewer** (checklist review), **scribe** (docs), **debugger** (read-only root
cause of a stuck failure), **mapper** (knowledge notes for existing code). Packs add more.

## Team size
Max 3 workers at once: 2 on agy + 1 on Codex (fewer if `SETUP.md` has less). Never two workers on the same files.
- **Tiny** (<30 lines, or faster to write than to explain): do it yourself.
- **Small** (1 file): 1 worker → you check and review.
- **Medium** (2-4 files): spec → 2 builders in parallel (different harnesses) → full check → checks by risk → fix, commit.
- **Large** (5+ files): write `SPEC.md` first → builders in waves of max 3 → integrate → checks by risk per part → scribe → final review.
- **Checks by risk** (give every piece a risk in the plan): low = the script's check + your review; medium = a tester
  OR a reviewer; high (security, data, money, concurrency) = tester AND reviewer AND `security-reviewer` if the pack has it.

## Running a worker (from the project root, in the background: 1-8 minutes)
```bash
python agent/delegate.py --role builder --task-file .worker/t1.md --part shop --files src/shop.py tests/test_shop.py --include src/shop.py
```
Always give `--files` (what it may change). Tester/reviewer runs need `--after <builder run id>` or `--after lead`.

## Writing a task (base rules, role rules and PROJECT notes are added automatically)
- **Goal** (1 sentence), **Files** (exact paths to create/change), **Spec** (exact: signatures, formulas, messages,
  wording, edge cases), **Must cover:** (cases the tests or the text must handle).
- Paste the spec and `--include` the files it needs: each extra call resends ~5-20k tokens.
- Create new folders yourself before delegating: workers can't make folders.
- Exact and complete; never vague about behaviour. Never "Done when: tests pass"; write "Must cover: ...".
- Reviewer task: the checklist is in its rules. Add 2-4 questions about the riskiest part, paste the spec section
  and the diff, and `--include` each changed file.

## Review (always, by you)
- Summary first: `files:` (with +/- line counts), `NOT IN --files`, and `check:`, which the script really ran: trust
  it over the worker's report. Check `git status` even after a timeout.
- Run `check_all` from `PROJECT.md`. If it is empty, read the result against the spec yourself.
- Worker tests can be wrong: decide whether the test or the work is wrong.
- Reviewer findings are often wrong: verify each before acting. Fact-check every number a scribe writes.
- Bad result: never the same worker a third time. Exit 7 with no progress → `debugger` (`--after` the builder run,
  `--include` the files) → a fresh `builderplus` run with its diagnosis in the task, or do it yourself.
- Tell the user which roles/models did what and what you changed after review.

## Hard rules (every task)
- `denied: RAN A COMMAND` on a Codex run: stop using Codex and tell the user.
- **Private project** (`private:` in `PROJECT.md` is anything but `no`): agy and Codex only.
- Never agy `claude-opus-4-6-thinking`; agy `claude-sonnet-4-6` only for reviewers.
- Never name a secret (`.env*`, keys, credentials) in `--include` or `--files`.
- Never create `AGENTS.md` / `GEMINI.md` here: agy and Codex load them into every worker as rules.
- The check command comes from `PROJECT.md`, never from a worker: it runs outside the sandbox, as you.
- Never `--dangerously-skip-permissions`, never agy `--mode plan` for workers.
- Git: no AI attribution in commits, pushes or PRs (no `Co-Authored-By: Claude`, no "Generated with Claude Code").

## Read when relevant
| Topic | File | Read when... |
|---|---|---|
| Flags, paths, exit codes, private/Codex | `agent/docs/running-workers.md` | a run exits non-zero, you need a flag beyond the basic command, or the project is private / uses Codex |
| Knowledge map | `agent/docs/knowledge-map.md` | planning a piece of an existing project, committing a piece, or touching `knowledge/` |
| Setup upkeep | `agent/docs/setup-maintenance.md` | changing roles, models or `agent/` scripts, or the user installs a tool or signs in |
| Picking models | `agent/MODELS.md`, `agent/models.json` | making a new role or changing a `models:` line |
| Project settings | `PROJECT.md` | before the first delegation of a session (check commands, worker notes) |
