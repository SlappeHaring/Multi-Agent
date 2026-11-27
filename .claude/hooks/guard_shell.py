#!/usr/bin/env python3
"""PreToolUse hook (Bash|PowerShell): the project rules a shell command can break. Exit 2 blocks the call and
shows stderr to Claude; anything it can't parse passes.

1. No AI attribution in `git commit` / `gh pr create|edit` messages, also in a `-F` / `--body-file` message file.
   Only lines that *are* attribution count (at a line start or right after a quote), so a message that merely
   describes the rule passes. (The "attribution" setting already turns Claude Code's own trailers off.)
2. `git commit` runs `agent/check_docs.py` first (broken links, orphans, missing files in the notes).
3. `delegate.py` runs need `--files`, except reviewer-base roles (they change nothing). Without it the run summary
   can't flag changes outside the task, and delegate.py can't see two workers on the same files.
4. No shell command may create AGENTS.md / GEMINI.md (guard_files.py covers Write/Edit).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

AT_COMMAND = r'(?:^|[;&|(\n{]|\$\()\s*(?:sudo\s+)?'   # where a command starts, so text that only mentions one doesn't count
GIT_COMMIT = re.compile(AT_COMMAND + r'git(?:\.exe)?(?:\s+-[cC]\s+\S+|\s+--?[\w-]+(?:=\S+)?)*\s+commit(?![\w-])', re.I | re.M)
GH_PR = re.compile(AT_COMMAND + r'gh(?:\.exe)?\s+pr\s+(?:create|edit)(?![\w-])', re.I | re.M)
ATTRIBUTION = re.compile(
    r'''(?:^|["'])[^\w\n]*(?:Co-Authored-By:[^\n]*(?:Claude|anthropic)|Generated with \[?Claude|Claude-Session:)''',
    re.I | re.M)
MESSAGE_FILE = re.compile(r'''(?:^|\s)(?:-F|--file|--body-file)(?:\s+|=)(?:"([^"]+)"|'([^']+)'|(\S+))''')
SEGMENT = re.compile(r'\n|;|&&|\|\||\|')
DELEGATE = re.compile(r'''\bpy(?:thon[\d.]*)?(?:\.exe)?["']?\s+(?:-\S+\s+)*["']?(?:\S*[\\/])?delegate\.py\b''', re.I)
BLOCKED_NAME = r'''(?:[^\s"';|&>]*[\\/])?(?:agents|gemini)\.md\b'''
REDIRECT_TO_BLOCKED = re.compile(r'''>{1,2}\s*["']?''' + BLOCKED_NAME, re.I)
WRITE_VERB = re.compile(r'^\s*(?:sudo\s+)?(?:git\s+)?(?:touch|tee|cp|mv|ln|install|New-Item|ni|Set-Content|Add-Content|'
                        r'Out-File|Copy-Item|cpi|copy|Move-Item|move|mi|Rename-Item|ren|rni)\b', re.I)
NAMES_BLOCKED = re.compile(r'''(?:^|[\s"'\\/=])(?:agents|gemini)\.md\b''', re.I)


def block(msg):
    print('Blocked by .claude/hooks/guard_shell.py: ' + msg, file=sys.stderr)
    sys.exit(2)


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


def check_attribution(cmd, cwd):
    if any(ATTRIBUTION.search(text) for text in [cmd] + message_files(cmd, cwd)):
        block("this project's commits and PRs carry no AI attribution (no Co-Authored-By: Claude, "
              "no 'Generated with Claude Code', no Claude-Session). Run the command again without those lines.")


def check_docs(root):
    script = root / 'agent' / 'check_docs.py'
    if not script.exists():
        return
    try:
        r = subprocess.run([sys.executable, str(script)], cwd=str(root), capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return   # can't run it: don't block the commit on the hook's own trouble
    if r.returncode != 0:
        out = (r.stdout + r.stderr).strip().splitlines()
        block('python agent/check_docs.py fails, fix the notes before committing (knowledge-map skill):\n'
              + '\n'.join(out[-40:]))


def role_base(root, role):
    try:
        text = (root / 'agent' / 'roles' / f'{role}.md').read_text(encoding='utf-8-sig')
    except OSError:
        return ''
    m = re.search(r'^base:\s*(\w+)', text, re.M)
    return m.group(1).lower() if m else 'builder'


def check_delegate(seg, root):
    if not DELEGATE.search(seg) or re.search(r'(?:^|\s)(?:-h|--help)\b', seg):
        return
    if re.search(r'(?:^|\s)--files(?:\s|=)', seg):
        return
    m = re.search(r'''--role(?:\s+|=)["']?([\w.-]+)''', seg)
    if m and role_base(root, m.group(1)) == 'reviewer':
        return
    block('give delegate.py --files <what the worker may change> (CLAUDE.md: always give it). Without it the '
          "summary can't flag changes outside the task and delegate.py can't stop two workers on the same files. "
          'Only reviewer-base roles may leave it out.')


def check_blocked_names(seg):
    if REDIRECT_TO_BLOCKED.search(seg) or (WRITE_VERB.search(seg) and NAMES_BLOCKED.search(seg)):
        block('AGENTS.md / GEMINI.md are not allowed in this project: agy and Codex load them into every worker as '
              'rules. Put worker rules in agent/bases/, agent/roles/ or the Worker notes in PROJECT.md instead.')


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode('utf-8', 'replace'))   # Claude Code sends UTF-8
    except ValueError:
        return 0   # no usable input: don't block
    cmd = str((data.get('tool_input') or {}).get('command') or '')
    cwd = data.get('cwd') or '.'
    root = Path(os.environ.get('CLAUDE_PROJECT_DIR') or cwd)
    commit, pr = GIT_COMMIT.search(cmd), GH_PR.search(cmd)
    if commit or pr:
        check_attribution(cmd, cwd)
        if commit:
            check_docs(root)
        return 0   # a commit or PR message may mention anything: skip the checks on its text below
    for seg in SEGMENT.split(cmd):
        check_delegate(seg, root)
        check_blocked_names(seg)
    return 0


if __name__ == '__main__':
    sys.exit(main())
