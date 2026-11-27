# Worker cap, file locks and more rules enforced (2026-11-27)
> delegate.py now refuses a 4th worker and two workers on the same files (exit 8); hooks require --files, run check_docs before commits and catch AGENTS.md from the shell; a git commit-msg hook refuses attribution in every commit.

Back to [Notes](README.md). Follows [Guides as skills, hard rules backed by hooks](2026-11-27-claude-native-skills-and-hooks.md).

- Why: these rules were written in CLAUDE.md and the skills but nothing enforced them. A forgotten one either loses
  work (two workers on one file) or breaks the template (AGENTS.md, attribution in history).
- `guard_commit.py` became `guard_shell.py` (one hook for all Bash/PowerShell rules, one Python start per call):
  - attribution, as before;
  - `git commit` runs `agent/check_docs.py` first and is blocked on errors (about 0.1 s);
  - `delegate.py` runs need `--files`, except reviewer-base roles (read from `agent/roles/<role>.md`);
  - a shell write to `AGENTS.md` / `GEMINI.md` (redirect, `touch`, `cp`, `mv`, `tee`, `New-Item`, `Out-File`, ...) is
    blocked; reading or deleting them is not. Commit and PR commands skip this check (their message may mention it).
- `delegate.py` locks: `.worker/locks/<run id>.json` per running run, a short `.mutex` around taking one. Caps in
  `agent/models.json` (`caps`: total 3, agy 2, codex 1). A full harness is skipped in the chain, also when the
  chain falls back mid-run. Stale locks (dead pid, older than a day) are removed. Exit 8 = busy.
- Git hook: `agent/githooks/commit-msg` (sh, LF via `.gitattributes`) → `commit_msg.py`, which loads the pattern
  from `guard_shell.py`. `check_setup.py` sets `core.hooksPath` when it is unset and never overrides another.
- Tests: 100 in total (`test_hooks.py` 32, `Locks` in `test_delegate.py` 9).
- First live catch, while writing this note: the shell hook took `printf '... git commit-msg ...'` for a commit.
  Commands now only count at a command start (line start, after `;` `&&` `|` `(` `$(`), with `commit` as a word.
- Limits: `--files` globs are compared to each other, not expanded (`src/a*` and `src/*.py` don't count as an
  overlap). A `python -c` that writes AGENTS.md still gets past the shell hook.
