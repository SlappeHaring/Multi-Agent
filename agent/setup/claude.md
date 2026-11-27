# Claude Code (the Lead)

1. Install Claude Code (desktop app, or the CLI) and sign in with your Claude plan.
2. Open this folder in it. Claude reads `CLAUDE.md` automatically and takes the Lead role.
3. Python must be on your PATH as `python`: the project's hooks (`.claude/hooks/`) run with it.
4. Nothing else to configure. Claude runs workers through `agent/delegate.py`.

## Project settings (`.claude/settings.json`)
- Runs `delegate.py`, `check_setup.py`, `check_docs.py` and the script tests without asking; asks before
  `bench.py` (it spends worker quota); never reads `.env`, key or credential files.
- No AI attribution on commits or PRs.
- Hooks: block an `AGENTS.md` / `GEMINI.md` file, an AI-attribution commit, a commit while
  `agent/check_docs.py` fails, and a worker run without `--files`; say at session start what is still to set up.
- Git hook (`agent/githooks/commit-msg`): refuses AI attribution in every commit, yours too.
  `python agent/check_setup.py` turns it on (`git config core.hooksPath agent/githooks`).
- Personal changes go in `.claude/settings.local.json` (git-ignored by Claude Code), not in this file.

## Code mode (on in this project)
Code mode lets the Lead run tools as JavaScript scripts: many reads/commands in one step, fewer round-trips.
It is on for this folder through `.claude/settings.json`:

```json
{
  "env": {
    "CLAUDE_CODE_EXPERIMENTAL_CODE_MODE": "1"
  }
}
```

It is experimental: if it misbehaves, remove that line and restart Claude Code.
