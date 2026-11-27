---
name: setup-maintenance
description: "Keeping the multi-agent setup itself up to date: role files, model chains, agent/MODELS.md, agent/models.json, editing delegate.py, tool installs and sign-ins, setup notes and script tests. Use when changing roles or models, editing scripts in agent/, picking models for a new role, or after the user installs a tool or signs in."
---

# Keeping the setup up to date

## Roles and models
- A role is `agent/roles/<name>.md`: `base` (builder | tester | reviewer | scribe), `models` (the chain of
  `agy:<model>` / `codex:<model>[:<effort>]`, first = main; unavailable workers are skipped, busy/quota errors move
  on to the next), `does`. Format: `templates/roles/ROLE-TEMPLATE.md`.
- Packs add roles: `templates/packs/*/roles/`.
- Picking models for a new role: `agent/MODELS.md`. Models, families and harness rules the script knows:
  `agent/models.json`.
- A model gets better/worse → `agent/MODELS.md` and the `models:` lines of the affected roles. A new model,
  provider or limit → `agent/models.json`. Rate models with `python agent/bench.py --workers <worker> ...`.

## Editing delegate.py
- The worker commands it builds: never agy `--dangerously-skip-permissions`, never agy `--mode plan` (agy runs with
  `--mode accept-edits`). Codex keeps its shell off; a run that still ran one is reported as `denied: RAN A COMMAND`.
- Secret paths are refused with exit 4 and denied to every worker: keep it that way.
- Every agy model id (role chains, `--model`, `--worker`, bench `--workers`) must be in `agy_models` in
  `agent/models.json`, or the run stops with exit 2. It catches typos in model ids. To rate a new agy model, add it to `agy_models` first.

## Tools and sign-ins
- User installs a tool or signs in → run `python agent/check_setup.py` again.
- `agy` or `codex` not found right after installing: the PATH is stale, tell the user to restart the app.
- `python3` if `python` is missing (also inside `check_one`).
- Code mode (`CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1`) is on in this project's `.claude/settings.json` `env`. It is
  experimental: if it misbehaves, remove that line (`agent/setup/claude.md`).

## Hooks and project settings
- `.claude/settings.json`: permissions (allow / ask / deny), attribution off, code mode, hooks. Shared with
  everyone who clones the template: keep personal settings in `.claude/settings.local.json`.
- `.claude/hooks/*.py` read the hook JSON on stdin; exit 2 blocks the call and shows stderr to Claude. They run with
  `python` (exec form, no shell). Changes take effect in a new session.
  - `guard_files.py` (Write|Edit): no `AGENTS.md` / `GEMINI.md`.
  - `guard_shell.py` (Bash|PowerShell): attribution in commits/PRs (also `-F` / `--body-file` files),
    `check_docs.py` before `git commit`, `--files` on `delegate.py` runs (reviewer-base roles exempt), no shell
    command creating `AGENTS.md` / `GEMINI.md`.
  - `session_start.py`: reports unfilled `GOAL.md` / `PROJECT.md` / missing `SETUP.md`.
- Git hook: `agent/githooks/commit-msg` (+ `commit_msg.py`, same pattern as `guard_shell.py`) refuses attribution
  in every commit, the user's too. `check_setup.py` sets `core.hooksPath` to `agent/githooks` when it is unset,
  and never overrides another value. `.gitattributes` keeps the shell script LF.
- Worker cap and file locks live in `delegate.py` (caps in `agent/models.json`), not in a hook.
- Tests: `agent/tests/test_hooks.py` (hooks, git hook), `agent/tests/test_delegate.py` (`Locks`).

## Lessons and tests
- New measurement or lesson about the setup → a new note in `agent/notes/` + one line in its `README.md`.
- Tests for the scripts: `python -m unittest discover -s agent/tests`.
