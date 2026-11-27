# CLAUDE.md as a map (2026-11-21)
> CLAUDE.md 8,573 → 5,291 characters (104 → 69 lines): situational guides moved to agent/docs/ behind a "Read when" table; hard rules stay inline.

Back to [Notes](README.md). Later: the guides moved again, to skills ([2026-11-27](2026-11-27-claude-native-skills-and-hooks.md)).

- Why: CLAUDE.md is in context for every message. Rules needed only for some tasks cost context and dilute the
  rules that matter every time.
- Moved out: worker flags, path/secret details, exit-code table, private/Codex details
  (`agent/docs/running-workers.md`); knowledge-map workflow (`agent/docs/knowledge-map.md`); role format, model
  upkeep, tool installs, script tests (`agent/docs/setup-maintenance.md`).
- Kept inline (used on nearly every task, or too costly to miss): roles summary, team size and checks by risk, the
  basic `delegate.py` command, writing a task, review, and a "Hard rules" block.
- The table uses plain paths, not `@` imports: an `@` import loads the file at startup, which defeats the point.
- Untested: whether the Lead reliably opens a guide on its trigger. Watch for runs that miss a moved rule
  (e.g. `check_docs.py` before a commit) and move that rule back inline if it happens.
