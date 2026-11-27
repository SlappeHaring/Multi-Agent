# Guides as skills, hard rules backed by hooks (2026-11-27)
> agent/docs/ and agent/START.md became skills in .claude/skills/; three hooks back up the hard rules; settings add attribution off, deny-reads for secrets, bench.py on ask.

Back to [Notes](README.md).

- Why: a skill's description sits in context and Claude Code loads the body when the topic comes up, so the
  "Read when" table in CLAUDE.md is no longer needed. A hook enforces a rule even when the Lead forgets it.
- Moved: `agent/docs/running-workers.md`, `knowledge-map.md`, `setup-maintenance.md` and `agent/START.md` →
  `.claude/skills/<name>/SKILL.md`. Each "Read when" line became the skill's `description`. Text changes:
  setup-maintenance (code mode now on, new "Hooks and project settings" section), start (file table rows for
  `.claude/`); the rest is as before.
  New user-only skill: `/bench` (`disable-model-invocation`, it spends worker quota).
- Hooks (`.claude/hooks/`, Python, exec form with `args` so no shell is involved):
  - `guard_files.py` (PreToolUse Write|Edit): blocks `AGENTS.md` / `GEMINI.md`.
  - `guard_commit.py` (PreToolUse Bash|PowerShell): blocks `git commit` / `gh pr create|edit` with an AI
    attribution line, also in a `-F` / `--body-file` message file. Only lines that are attribution count, so a
    message that describes the rule passes.
  - `session_start.py` (SessionStart): prints what is still to set up (GOAL.md, PROJECT.md, SETUP.md), nothing
    when all is done.
- Settings: `attribution` commit/pr empty; Read denied for `.env*`, keys and credentials; `check_docs.py` allowed;
  `bench.py` moved from allow to ask; code mode on in the project file.
- Kept inline in CLAUDE.md anyway: the AGENTS.md and attribution hard rules (a shell redirect or an unread message
  file gets past the hooks) and the pointer to the start skill (hooks don't run if `python` is missing).
- Tests: `agent/tests/test_hooks.py` feeds each hook its JSON on stdin (17 cases).
- Untested: whether the Lead opens a skill as reliably as it followed the table. Same watch as in
  [CLAUDE.md as a map](2026-11-21-claude-md-as-map.md).
