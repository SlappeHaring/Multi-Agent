"""Tests for the Claude Code hooks in .claude/hooks/: each runs as Claude Code runs it (hook JSON on stdin)."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HOOKS = Path(__file__).resolve().parents[2] / '.claude' / 'hooks'


def run_hook(name, payload, env=None):
    """Send the payload as raw UTF-8 bytes (as Claude Code does), with Python's UTF-8 mode off."""
    stdin = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
    env = {**os.environ, 'PYTHONUTF8': '0', **(env or {})}
    env.pop('PYTHONIOENCODING', None)
    r = subprocess.run([sys.executable, str(HOOKS / name)], input=stdin.encode('utf-8'), capture_output=True,
                       env=env, timeout=30)
    return subprocess.CompletedProcess(r.args, r.returncode, r.stdout.decode('utf-8', 'replace'),
                                       r.stderr.decode('utf-8', 'replace'))


def bash(command, cwd='.'):
    return {'tool_name': 'Bash', 'tool_input': {'command': command}, 'cwd': cwd}


class TestGuardFiles(unittest.TestCase):
    def check(self, path):
        return run_hook('guard_files.py', {'tool_name': 'Write', 'tool_input': {'file_path': path}})

    def test_blocks_agents_md_windows_path(self):
        r = self.check(r'C:\proj\sub\AGENTS.md')
        self.assertEqual(r.returncode, 2)
        self.assertIn('AGENTS.md', r.stderr)

    def test_blocks_gemini_md_any_case(self):
        self.assertEqual(self.check('/proj/gemini.md').returncode, 2)

    def test_normal_file_passes(self):
        self.assertEqual(self.check('/proj/agent/roles/builder.md').returncode, 0)
        self.assertEqual(self.check('/proj/MY-AGENTS.md').returncode, 0)

    def test_bad_input_passes(self):
        self.assertEqual(run_hook('guard_files.py', 'not json').returncode, 0)


class TestGuardCommit(unittest.TestCase):
    def check(self, command, cwd='.'):
        return run_hook('guard_commit.py', bash(command, cwd))

    def test_blocks_bash_heredoc_trailer(self):
        cmd = 'git commit -m "$(cat <<\'EOF\'\nFix shop\n\nCo-Authored-By: Claude Opus <noreply@anthropic.com>\nEOF\n)"'
        r = self.check(cmd)
        self.assertEqual(r.returncode, 2)
        self.assertIn('no AI attribution', r.stderr)

    def test_blocks_powershell_here_string(self):
        cmd = "git commit -m @'\nFix shop\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n'@"
        self.assertEqual(self.check(cmd).returncode, 2)

    def test_blocks_second_m_trailer(self):
        self.assertEqual(self.check('git commit -m "Fix" -m "Co-Authored-By: Claude <x@y>"').returncode, 2)

    def test_blocks_gh_pr_generated_line(self):
        cmd = 'gh pr create --title T --body "Summary\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)"'
        self.assertEqual(self.check(cmd).returncode, 2)

    def test_blocks_message_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, 'msg.txt').write_text('Fix shop\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n',
                                            encoding='utf-8')
            self.assertEqual(self.check('git commit -F msg.txt', cwd=tmp).returncode, 2)
            self.assertEqual(self.check('gh pr create --title T --body-file "msg.txt"', cwd=tmp).returncode, 2)

    def test_blocks_non_ascii_message(self):
        cmd = 'git commit -m "📝 Fix Łódź totals\n\nCo-Authored-By: Claude <noreply@anthropic.com>"'
        self.assertEqual(self.check(cmd).returncode, 2)

    def test_clean_commit_passes(self):
        self.assertEqual(self.check('git commit -m "Fix shop totals"').returncode, 0)

    def test_message_describing_the_rule_passes(self):
        cmd = 'git commit -m "Hooks: block commits with a `Co-Authored-By: Claude` trailer"'
        self.assertEqual(self.check(cmd).returncode, 0)

    def test_other_command_with_the_text_passes(self):
        self.assertEqual(self.check('echo "Co-Authored-By: Claude" > notes.txt').returncode, 0)

    def test_missing_message_file_passes(self):
        self.assertEqual(self.check('git commit -F does-not-exist.txt').returncode, 0)

    def test_bad_input_passes(self):
        self.assertEqual(run_hook('guard_commit.py', '').returncode, 0)


class TestSessionStart(unittest.TestCase):
    def run_in(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                Path(tmp, name).write_text(text, encoding='utf-8')
            return run_hook('session_start.py', {'hook_event_name': 'SessionStart'}, env={'CLAUDE_PROJECT_DIR': tmp})

    def test_silent_when_set_up(self):
        r = self.run_in({'GOAL.md': '# Goal\nA shop.', 'PROJECT.md': '# Project\n', 'SETUP.md': '# Setup\n'})
        self.assertEqual((r.returncode, r.stdout), (0, ''))

    def test_reports_what_is_missing(self):
        r = self.run_in({'GOAL.md': '**Status:** NOT WRITTEN YET', 'PROJECT.md': '**Status:** NOT FILLED IN YET'})
        self.assertEqual(r.returncode, 0)
        for text in ('GOAL.md is not written', 'PROJECT.md is not filled', 'SETUP.md does not exist', 'start skill'):
            self.assertIn(text, r.stdout)


if __name__ == '__main__':
    unittest.main()
