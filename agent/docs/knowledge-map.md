# Knowledge map workflow

Read when: planning a piece of an existing project, committing a piece, or touching `knowledge/`.

`knowledge/` holds small linked notes instead of reading the codebase (see `knowledge/README.md`).

## Finding a note
- `python agent/check_docs.py --find <words>`: one line per note (path + summary, best first). Read only that note.
- Browse the indexes only when you have no word to search.

## Before planning a piece
- Read its system note: it names the files to `--include`. Give workers that note too.

## After a piece is committed
- Its system note must match the code. New or changed via a scribe:
  `--files <the note> --include <the note> <changed files>`, template in `templates/notes/`.
- You fact-check every path and number the scribe writes, and add the index line yourself.
- A lesson → a finding note. A real choice → a decision note. One thing per note, never append to an old one.
- Update the map only when something lasting changed (an API, architecture, a decision, a lesson).

## Checking
- `python agent/check_docs.py` before every commit (broken links, orphans, missing files). Tiny projects may skip.
