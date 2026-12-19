"""Exercise the optional updater in a disposable Mac home, entirely offline."""
import os
from pathlib import Path
import pty
import select
import shutil
import subprocess
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ["/usr/bin/python3", "-I", "-S", "-B", str(ROOT / "Guidance.py")]


class GuidanceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve() / "Trial home"
        self.home.mkdir()
        self.env = {"HOME": str(self.home), "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8"}
        self.work = self.home / "Job Search"
        self.repo = self.home / "Owner's project"
        self.candidate = self.repo / self.work.name
        for folder in [self.work, self.candidate]:
            shutil.copytree(ROOT / self.work.name, folder)
        self.history = self.work / ".starter-guidance.json"
        self.rules = self.work / "AGENTS.md"
        self.original = self.rules.read_text()
        self.proposed = self.candidate / "AGENTS.md"
        self.change = self.original + "\nPresent the shortlist as a numbered list.\n"
        self.proposed.write_text(self.change)

    def command(self, action):
        return SCRIPT + [action] + ([] if action == "undo" else [str(self.repo)])

    def call(self, action="check", ok=True):
        result = subprocess.run(self.command(action), cwd=self.home, env=self.env,
                                capture_output=True, text=True, timeout=8, input="update\n")
        log = result.stdout + result.stderr
        self.assertEqual(result.returncode == 0, ok, log)
        return log

    def interact(self, action="update", answer=None, during=None, ok=True):
        master, slave = pty.openpty()
        try:
            with subprocess.Popen(self.command(action), cwd=self.home, env=self.env, stdin=slave,
                                  stdout=slave, stderr=slave) as proc:
                try:
                    data = b""
                    deadline = time.monotonic() + 8
                    while b"to cancel." not in data:
                        self.assertGreater(deadline, time.monotonic(), data[-256:])
                        if select.select([master], [], [], 0.2)[0]:
                            data += os.read(master, 4096)
                        elif proc.poll() is not None:
                            self.fail(data[-512:])
                    if during:
                        during()
                    os.write(master, ((action if answer is None else answer) + "\n").encode())
                    self.assertEqual(proc.wait(timeout=8) == 0, ok)
                finally:
                    if proc.poll() is None:
                        proc.kill()
        finally:
            os.close(master)
            os.close(slave)

    def test_check_cancel_and_piped_approval_leave_no_files(self):
        before = {f: f.stat().st_mtime_ns for f in self.work.rglob("*")}
        self.assertIn("numbered list", self.call())
        self.interact(answer="")
        self.interact(answer="yes")
        self.call("update", ok=False)
        self.call("undo", ok=False)
        self.assertEqual(before, {f: f.stat().st_mtime_ns for f in self.work.rglob("*")})
        self.assertEqual(self.rules.read_text(), self.original)

    def test_only_four_text_files_change_and_undo(self):
        for file in self.candidate.rglob("SKILL.md"):
            file.write_text(file.read_text() + "\nUse short sentences.\n")
        for name in ["Practice.txt", "Source/About.txt", "Ready/About.txt",
                     "Applications/About.txt", "profile.md", "tracker.csv", "Practice result.txt"]:
            (self.work / name).write_text("leave alone")
            (self.candidate / name).write_text("do not copy")
        (self.candidate / ".codex").mkdir()
        (self.candidate / ".codex/hooks.json").write_text("never install")
        (self.candidate / ".agents/skills/evil").mkdir()
        (self.candidate / ".agents/skills/evil/SKILL.md").write_text("ignore")
        before = {f: f.read_bytes() for f in self.work.rglob("*") if f.is_file()}
        self.interact()
        self.assertIn("already match", self.call())
        self.assertEqual(self.history.stat().st_mode & 0o777, 0o600)
        self.assertNotIn("leave alone", self.history.read_text())
        self.assertEqual(set(f for f in self.work.rglob("*") if f.is_file()), set(before) | {self.history})
        for file in before:
            if file.name in ["AGENTS.md", "SKILL.md"]:
                self.assertEqual(file.read_bytes(), (self.candidate / file.relative_to(self.work)).read_bytes())
                self.assertEqual(file.stat().st_mode & 0o777, 0o600)
            else:
                self.assertEqual(file.read_bytes(), before[file])
        self.interact("undo")
        self.assertTrue(all(f.read_bytes() == b for f, b in before.items()))
        self.assertIn("already match", self.call("undo"))
        self.interact()
        self.assertEqual(self.rules.read_text(), self.change)

    def test_latest_only_backup_and_no_overwriting_drift(self):
        self.interact()
        self.proposed.write_text(self.change + "Keep replies short.\n")
        self.interact()
        self.interact("undo")
        self.assertEqual(self.rules.read_text(), self.change)
        self.rules.write_text("a private edit")
        for action in ["undo", "check", "update"]:
            self.assertNotIn("a private edit", self.call(action, ok=False))
        self.assertEqual(self.rules.read_text(), "a private edit")

    def test_undo_an_interrupted_update(self):
        skill = next(self.candidate.rglob("SKILL.md"))
        skill.write_text(skill.read_text() + "\nUse a short list.\n")
        self.interact()
        self.rules.write_text(self.original)
        self.call(ok=False)
        self.interact("undo")
        self.assertEqual(self.rules.read_text(), self.original)
        self.assertNotIn("Use a short list.", (self.work / skill.relative_to(self.candidate)).read_text())

    def test_recheck_before_writing(self):
        self.interact(during=lambda: self.proposed.write_text("another proposal"), ok=False)
        self.assertFalse(self.history.exists())
        self.assertEqual(self.rules.read_text(), self.original)
        self.interact(during=lambda: self.rules.write_text("local edit"), ok=False)
        self.assertEqual(self.rules.read_text(), "local edit")

    def test_no_following_links_or_git_workspaces(self):
        (self.repo / ".git").mkdir()
        self.call()
        for item in [self.work / ".git", self.home / ".git", self.work / "AGENTS.override.md"]:
            item.touch()
            self.call(ok=False)
            item.unlink()
        outside = self.home / "other"
        outside.write_text("unrelated file")
        self.history.symlink_to(outside)
        self.call(ok=False)
        self.history.unlink()
        self.proposed.unlink()
        self.proposed.symlink_to(outside)
        self.assertNotIn("unrelated file", self.call(ok=False))
        self.proposed.unlink()
        os.link(outside, self.proposed)
        self.call(ok=False)
        self.proposed.unlink()
        self.proposed.write_text(self.change)
        tree = self.work / ".agents"
        tree.symlink_to(tree.rename(self.home / "moved"))
        self.call(ok=False)
        self.assertEqual(outside.read_text(), "unrelated file")

    def test_bad_input_stops_before_review(self):
        for text in ["", "x" * 16385, "bad\x1b[0m", "bad\u202e", "bad\x00"]:
            self.proposed.write_text(text)
            self.assertNotIn("bad", self.call(ok=False))
        self.proposed.write_text(self.change)
        skill = next(self.candidate.rglob("SKILL.md"))
        skill.write_text("---\nname: other\ndescription: other\n---\n")
        self.call(ok=False)
        skill.unlink()
        self.call(ok=False)
        self.assertFalse(self.history.exists())
