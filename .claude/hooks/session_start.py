#!/usr/bin/env python3
"""SessionStart hook: tell the Lead where the project stands, so CLAUDE.md doesn't have to.

Plain stdout with exit 0 is added to Claude's context. It prints nothing when everything is set up,
so a normal session costs zero extra tokens.
"""
import os
from pathlib import Path

root = Path(os.environ.get('CLAUDE_PROJECT_DIR') or '.')


def has(name, marker):
    f = root / name
    try:
        return marker in f.read_text(encoding='utf-8-sig')
    except OSError:
        return False


facts = []
if has('GOAL.md', 'NOT WRITTEN YET'):
    facts.append('GOAL.md is not written yet.')
if has('PROJECT.md', 'NOT FILLED IN YET'):
    facts.append('PROJECT.md is not filled in yet.')
if not (root / 'SETUP.md').exists():
    facts.append('SETUP.md does not exist on this machine yet (python agent/check_setup.py writes it).')
if facts:
    print('Project status (from .claude/hooks/session_start.py): ' + ' '.join(facts)
          + ' The start skill (/start) holds the setup steps for a new project.')
