"""Exercise the actual macOS launcher without changing the signed-in user's home."""
import os
import pty
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = "My First Codex Project"


class StarterTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "Tester's home"
        self.home.mkdir()
        self.project = self.home / FOLDER
        self.package = self.root / "Download copy"
        self.package.mkdir()
        self.launcher = self.package / "Start.command"
        shutil.copy2(ROOT / self.launcher.name, self.launcher)
        self.source = self.package / FOLDER
        shutil.copytree(ROOT / FOLDER, self.source)
        self.env = {"HOME": str(self.home), "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8"}

    def call(self, *args, ok=True, stdin=subprocess.DEVNULL):
        result = subprocess.run([self.launcher, *args], env=self.env, cwd=self.root, stdin=stdin,
                                capture_output=True, text=True, timeout=12)
        self.assertEqual(result.returncode == 0, ok, (result.stdout, result.stderr))
        return result.stdout

    def answer(self, text):
        master, slave = pty.openpty()
        try:
            os.write(master, (text + "\n").encode())
            return self.call(stdin=slave)
        finally:
            os.close(master)
            os.close(slave)

    def test_default_and_check_are_read_only(self):
        for args in [(), ("--check",), ("--guide",), ("--help",)]:
            self.call(*args)
        self.call("--unknown", ok=False)
        self.call("--setup", "extra", ok=False)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_consent(self):
        for reply in ("", "no", "yesterday"):
            self.answer(reply)
            self.assertFalse(self.project.exists())
        self.assertIn("Calculator", self.answer("YES\nyes"))
        self.assertTrue(self.project.is_dir())

    def test_only_two_files_and_no_replacements(self):
        (self.source / "unrelated.txt").write_text("exclude me")
        self.call("--setup")
        self.assertEqual(self.project.stat().st_mode & 0o777, 0o700)
        self.assertEqual({p.name for p in self.project.iterdir()}, {"AGENTS.md", "Picnic.txt"})
        original = {}
        for path in self.project.iterdir():
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(path.read_bytes(), (self.source / path.name).read_bytes())
            original[path] = path.stat().st_mtime_ns
        self.call("--setup")
        for path in original:
            self.assertEqual(path.stat().st_mtime_ns, original[path])
        note = self.project / "Picnic.txt"
        note.write_text("my edited note")
        self.call("--setup", ok=False)
        self.assertEqual(note.read_text(), "my edited note")

    def test_existing_unrelated_folder_or_file(self):
        self.project.write_text("keep it")
        self.call("--setup", ok=False)
        self.assertEqual(self.project.read_text(), "keep it")
        self.project.rename(self.home / "kept")
        self.project.mkdir()
        self.call("--setup", ok=False)
        self.assertFalse(list(self.project.iterdir()))

    def test_no_symlink_targets(self):
        other = self.root / "outside"
        other.mkdir()
        self.project.symlink_to(other)
        self.call("--setup", ok=False)
        self.assertFalse(list(other.iterdir()))
        self.project.unlink()
        self.project.symlink_to(self.root / "missing")
        self.call("--setup", ok=False)
        self.assertFalse((self.root / "missing").exists())

    def test_reject_missing_and_linked_examples(self):
        note = self.source / "Picnic.txt"
        note.unlink()
        self.call("--setup", ok=False)
        note.symlink_to(self.source / "AGENTS.md")
        self.call("--setup", ok=False)
        self.assertFalse(self.project.exists())

    def test_preserve_git_home(self):
        (self.home / ".git").mkdir()
        self.call("--setup", ok=False)
        self.assertFalse(self.project.exists())

    def test_missing_tools_never_auto_install(self):
        # Test a copy with stand-ins. No Apple installation or real developer tools.
        for name, script in {
            "xcode-select": 'if [ "$1" = "--install" ]; then echo requested; exit 0; fi; exit 1',
            "xcrun": "exit 1", "git": "exit 1"
        }.items():
            tool = self.root / name
            tool.write_text("#!/bin/sh\n" + script + "\n")
            tool.chmod(0o700)
            self.launcher.write_text(self.launcher.read_text().replace("/usr/bin/" + name, str(tool)))
        self.assertNotIn("requested", self.call("--git"))
        self.assertNotIn("requested", self.call("--setup"))
        self.assertIn("requested", self.call("--install-git"))

    def test_existing_git_does_not_request_installer(self):
        tool = self.root / "fake-tool"
        tool.write_text('#!/bin/sh\ncase "$1" in --install) exit 1;; --version) echo available;; esac\n')
        tool.chmod(0o700)
        for name in ["xcode-select", "xcrun", "git"]:
            self.launcher.write_text(self.launcher.read_text().replace("/usr/bin/" + name, str(tool)))
        self.assertIn("available", self.call("--install-git"))
        self.assertEqual(list(self.home.iterdir()), [])

    def test_verify_only_checks_for_regular_nonempty_result(self):
        self.call("--verify", ok=False)
        self.call("--setup")
        result = self.project / "Checklist.txt"
        self.call("--verify", ok=False)
        result.symlink_to(self.project / "Picnic.txt")
        self.call("--verify", ok=False)
        result.unlink()
        result.touch()
        self.call("--verify", ok=False)
        result.write_text("sample result")
        self.assertNotIn("sample result", self.call("--verify"))
        self.assertEqual(result.read_text(), "sample result")
