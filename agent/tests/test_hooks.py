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


class TestGuardShell(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)   # an empty project: no check_docs.py, no roles
        self.addCleanup(self.tmp.cleanup)

    def check(self, command, cwd='.'):
        return run_hook('guard_shell.py', bash(command, cwd), env={'CLAUDE_PROJECT_DIR': str(self.root)})

    def add(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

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
        self.assertEqual(run_hook('guard_shell.py', '').returncode, 0)

    # check_docs before a commit
    def test_commit_blocked_when_check_docs_fails(self):
        self.add('agent/check_docs.py', 'print("ERROR knowledge/x.md: broken link"); raise SystemExit(1)')
        r = self.check('git add -A && git commit -m "Fix shop"')
        self.assertEqual(r.returncode, 2)
        self.assertIn('broken link', r.stderr)

    def test_commit_passes_when_check_docs_passes(self):
        self.add('agent/check_docs.py', 'print("check_docs: 3 notes, 0 errors")')
        self.assertEqual(self.check('git -C . commit -m "Fix shop"').returncode, 0)

    def test_non_commit_git_skips_check_docs(self):
        self.add('agent/check_docs.py', 'raise SystemExit(1)')
        self.assertEqual(self.check('git log --oneline -- commit').returncode, 0)
        self.assertEqual(self.check('git status').returncode, 0)
        self.assertEqual(self.check("printf '%s' 'the git commit-msg hook' >> notes.md").returncode, 0)
        self.assertEqual(self.check('echo "run git commit later" > todo.md').returncode, 0)
        self.assertEqual(self.check('cd repo && (git commit -m x)').returncode, 2)
        self.assertEqual(self.check('$(git commit -m x)').returncode, 2)

    # delegate.py needs --files
    def test_delegate_without_files_blocked(self):
        r = self.check('python agent/delegate.py --role builder --task-file .worker/t1.md --part shop')
        self.assertEqual(r.returncode, 2)
        self.assertIn('--files', r.stderr)
        self.assertEqual(self.check(r'& python agent\delegate.py --role tester --after lead --task "x"').returncode, 2)

    def test_delegate_with_files_passes(self):
        self.assertEqual(self.check('python agent/delegate.py --role builder --task-file t.md --files src/a.py').returncode, 0)
        self.assertEqual(self.check('python3 agent/delegate.py --role scribe --task x --files=notes/a.md').returncode, 0)

    def test_delegate_reviewer_base_needs_no_files(self):
        self.add('agent/roles/debugger.md', '---\nbase: reviewer\nmodels: agy:x\n---\n')
        self.assertEqual(self.check('python agent/delegate.py --role debugger --after lead --task x').returncode, 0)
        self.assertEqual(self.check('python agent/delegate.py --help').returncode, 0)

    def test_other_python_scripts_pass(self):
        self.assertEqual(self.check('python agent/tests/test_delegate.py').returncode, 0)
        self.assertEqual(self.check('python -m unittest discover -s agent/tests').returncode, 0)
        self.assertEqual(self.check('grep -n "def main" agent/delegate.py').returncode, 0)

    # AGENTS.md / GEMINI.md from the shell
    def test_shell_creating_blocked_names(self):
        for cmd in ('echo rules > AGENTS.md', "cat >> sub/gemini.md <<'EOF'\nx\nEOF", 'touch AGENTS.md',
                    'cp notes.md GEMINI.md', 'echo x | tee ./AGENTS.md', 'New-Item -Path AGENTS.md -ItemType File',
                    "'x' | Out-File -FilePath C:\\p\\AGENTS.md", 'git mv old.md AGENTS.md'):
            self.assertEqual(self.check(cmd).returncode, 2, cmd)

    def test_shell_reading_blocked_names_passes(self):
        for cmd in ('cat AGENTS.md', 'grep -rn "AGENTS.md" .', 'rm AGENTS.md', 'git log -- GEMINI.md',
                    'echo "no AGENTS.md here" > notes.md', 'cp MY-AGENTS.md backup.md'):
            self.assertEqual(self.check(cmd).returncode, 0, cmd)

    def test_commit_message_may_mention_blocked_names(self):
        self.assertEqual(self.check('git commit -m "Hooks: touch AGENTS.md is blocked"').returncode, 0)


class TestGitCommitMsg(unittest.TestCase):
    """agent/githooks/commit_msg.py, run by the git commit-msg hook with the message file."""
    SCRIPT = HOOKS.parents[1] / 'agent' / 'githooks' / 'commit_msg.py'

    def check(self, message):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp, 'COMMIT_EDITMSG')
            f.write_text(message, encoding='utf-8')
            return subprocess.run([sys.executable, str(self.SCRIPT), str(f)], capture_output=True, text=True, timeout=30)

    def test_blocks_trailer(self):
        r = self.check('Fix shop\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n')
        self.assertEqual(r.returncode, 1)
        self.assertIn('Co-Authored-By: Claude <noreply@anthropic.com>', r.stderr)

    def test_blocks_generated_line(self):
        self.assertEqual(self.check('Fix\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\n').returncode, 1)

    def test_clean_and_describing_messages_pass(self):
        self.assertEqual(self.check('Fix shop totals\n').returncode, 0)
        self.assertEqual(self.check('Hooks: refuse a `Co-Authored-By: Claude` trailer\n').returncode, 0)

    def test_comment_lines_ignored(self):
        self.assertEqual(self.check('Fix\n# Co-Authored-By: Claude <x>\n').returncode, 0)

    def test_git_hooks_turned_on_once(self):
        sys.path.insert(0, str(self.SCRIPT.parents[1]))
        import check_setup
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(check_setup.git_hooks(Path(tmp))[0], 'no repo')
            subprocess.run(['git', 'init', '-q', tmp], check=True)
            self.assertEqual(check_setup.git_hooks(Path(tmp))[0], 'on (turned on now)')
            self.assertEqual(check_setup.git_hooks(Path(tmp))[0], 'on')
            subprocess.run(['git', '-C', tmp, 'config', 'core.hooksPath', '.husky'], check=True)
            self.assertIn('off', check_setup.git_hooks(Path(tmp))[0])   # someone else's hooks: left alone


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
