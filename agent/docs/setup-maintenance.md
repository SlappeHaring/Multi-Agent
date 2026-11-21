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

## Tools and sign-ins
- User installs a tool or signs in → run `python agent/check_setup.py` again.
- `agy` or `codex` not found right after installing: the PATH is stale, tell the user to restart the app.
- `python3` if `python` is missing (also inside `check_one`).

## Lessons and tests
- New measurement or lesson about the setup → a new note in `agent/notes/` + one line in its `README.md`.
- Tests for the scripts: `python -m unittest discover -s agent/tests`.
