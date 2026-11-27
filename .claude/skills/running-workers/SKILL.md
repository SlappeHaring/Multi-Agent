---
name: running-workers
description: "Flags, paths, secrets and exit codes for agent/delegate.py, plus Codex and private-project rules. Use when a delegate.py run exits non-zero, a run summary looks odd, you need a flag beyond the basic command, or a Codex run happens before the smoke test in agent/setup/codex.md has passed."
---

# Running workers: flags, paths, exit codes

The basic command and the hard rules are in `CLAUDE.md`; all flags: `python agent/delegate.py --help`.

## Flags
- `--part <name>`: fills `{name}` in `check_one`. The script runs that check after a builder/tester; a failure goes
  back to the worker (`--fix-rounds`, default 2; round 2 only if round 1 changed the failure). For a reviewer the
  check runs first and is pasted into its task.
- `--files <files or globs>`: what the task may change. Always give it: the summary then lists this run's own files,
  and anything else under `NOT IN --files` (another worker's files, or this worker left its scope: check which).
- `--include <files>`: pastes files into the task, so the worker spends no calls opening them.
- `--after <run id | lead>`: required for tester/reviewer roles. The script then skips every worker of the
  builder's model family (gemini / claude / gpt).
- `--model <agy model>` or `--worker <agy:... | codex:...[:effort]>`: force one worker (no chain, no fallback).
- `--conversation <id>`: follow-up on a result (max 2, then do it yourself).

## Paths and secrets
- `--include` and `--files` must stay inside the project and never name a secret (`.env*`, keys, credentials):
  exit 4.
- Every run, the script denies the worker each secret file it finds (agy: per-file deny rules; Codex: a deny-read
  profile). A secret file a worker changed always shows under `NOT IN --files`.

## Exit codes
| Code | Meaning | What to do |
|---|---|---|
| 0 | ok | Review the summary and the files. |
| 2 | bad input (role, task, worker, `--after`) | Fix the command. |
| 3 | timeout | Check `git status`: files often exist. |
| 4 | blocked: a path, or a Codex worker ran a command | A path: fix it. `RAN A COMMAND`: stop using Codex, tell the user. |
| 5 | empty answer | Retry once with another worker, or do it yourself. |
| 6 | worker error / quota / none available | Check `SETUP.md` and `agent/LIMITS.md`; try another role or worker. |
| 7 | check still failing | No progress → `debugger`, then a fresh `builderplus` or do it yourself (see `CLAUDE.md`). |

Full result of any run: the `.worker/run-<id>.json` named in the summary (`.worker/last.json` is the latest).

## Private projects and Codex
- `private:` in `PROJECT.md`: anything but `no` counts as private. Then `delegate.py` runs only the harnesses in
  `private_ok` (`agent/models.json`). Today that is both harnesses, so it only bites once a new harness is added.
- Before private code goes to Codex, "Improve the model for everyone" must be OFF in ChatGPT. Ask the user once;
  `SETUP.md` keeps the answer.
- Codex workers are built from Codex's docs. Until the smoke test in `agent/setup/codex.md` has passed, check every
  Codex run by hand (files, `denied:`, report).
- Codex uses the user's ChatGPT plan limits: at most 1 Codex worker at a time.
