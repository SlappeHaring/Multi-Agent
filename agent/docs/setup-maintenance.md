# Keeping the setup up to date

Read when: changing roles, models, `agent/models.json`, the scripts in `agent/`, or after the user installs a tool
or signs in.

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
- Code mode (`CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1` in settings.json `env`) is off by default. If `SETUP.md` does not
  say it is on, tell the user once how to turn it on (`agent/setup/claude.md`).

## Lessons and tests
- New measurement or lesson about the setup → a new note in `agent/notes/` + one line in its `README.md`.
- Tests for the scripts: `python -m unittest discover -s agent/tests`.
