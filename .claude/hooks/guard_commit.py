#!/usr/bin/env python3
"""PreToolUse hook (Bash|PowerShell): no AI attribution in commits or PRs.

The "attribution" setting in .claude/settings.json already turns Claude Code's own trailers off. This is the
backup for a message Claude writes by hand: it blocks `git commit` / `gh pr create|edit` commands whose message
has an AI attribution line. A message file (`git commit -F <file>`, `gh pr create --body-file <file>`) is read too.
Only lines that *are* attribution count (at a line start or right after a quote), so a message that merely
describes the rule still passes. Exit 2 blocks the call and shows stderr to Claude.
"""
import json
import re
import sys
from pathlib import Path

ACTION = re.compile(r'\bgit\b[^\n|;&]*\bcommit\b|\bgh\s+pr\s+(create|edit)\b', re.I)
ATTRIBUTION = re.compile(
    r'''(?:^|["'])[^\w\n]*(?:Co-Authored-By:[^\n]*(?:Claude|anthropic)|Generated with \[?Claude|Claude-Session:)''',
    re.I | re.M)
MESSAGE_FILE = re.compile(r'''(?:^|\s)(?:-F|--file|--body-file)(?:\s+|=)(?:"([^"]+)"|'([^']+)'|(\S+))''')


def message_files(cmd, cwd):
    """Text of each message file the command names (missing or unreadable files are skipped)."""
    texts = []
    for m in MESSAGE_FILE.finditer(cmd):
        name = next(g for g in m.groups() if g)
        if name == '-':
            continue
        path = Path(name) if Path(name).is_absolute() else Path(cwd) / name
        try:
            texts.append(path.read_text(encoding='utf-8-sig', errors='replace'))
        except OSError:
            pass
    return texts


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode('utf-8', 'replace'))   # Claude Code sends UTF-8
    except ValueError:
        return 0   # no usable input: don't block
    cmd = str((data.get('tool_input') or {}).get('command') or '')
    if not ACTION.search(cmd):
        return 0
    cwd = data.get('cwd') or '.'
    if any(ATTRIBUTION.search(text) for text in [cmd] + message_files(cmd, cwd)):
        print("Blocked by .claude/hooks/guard_commit.py: this project's commits and PRs carry no AI attribution "
              "(no Co-Authored-By: Claude, no 'Generated with Claude Code', no Claude-Session). "
              "Run the command again without those lines.", file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
