---
name: bench
description: "Rate worker models per role with agent/bench.py and update agent/MODELS.md. Only run when the user types /bench: it spends agy and Codex quota."
disable-model-invocation: true
argument-hint: "<worker> [<worker> ...] [--tasks <task> ...]"
---

# Benchmark worker models

Rate these workers: $ARGUMENTS

1. If no worker was given, read `SETUP.md` and ask the user which workers to rate
   (format `agy:<model>` or `codex:<model>[:<effort>]`). Every agy model must be in `agy_models` in `agent/models.json`.
2. Tell the user roughly what it costs before starting: each task is one worker job on their agy or ChatGPT plan
   (see `agent/LIMITS.md`). Codex shares the user's own Codex limits.
3. Run `python agent/bench.py --workers <workers> [--tasks <tasks>]` in the background.
4. When it finishes, show the scores per role, then propose changes to `agent/MODELS.md` and the `models:` lines in
   `agent/roles/`. Change them only after the user agrees.
5. Write the result as a new note in `agent/notes/` and add one line to `agent/notes/README.md`.
