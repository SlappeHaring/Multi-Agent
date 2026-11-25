# Claude Code (the Lead)

1. Install Claude Code (desktop app, or the CLI) and sign in with your Claude plan.
2. Open this folder in it. Claude reads `CLAUDE.md` automatically and takes the Lead role.
3. Turn on code mode (below), then restart Claude Code.
4. Nothing else to configure. Claude runs workers through `agent/delegate.py`.

## Code mode (recommended)
Code mode lets the Lead run tools as JavaScript scripts: many reads/commands in one step, fewer round-trips.
It is not on by default. Turn it on in `~/.claude/settings.json` (all projects) or `.claude/settings.json` (this project):

```json
{
  "env": {
    "CLAUDE_CODE_EXPERIMENTAL_CODE_MODE": "1"
  }
}
```

Restart Claude Code after changing it. It is experimental: if it misbehaves, remove the line.

