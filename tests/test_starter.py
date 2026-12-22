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
        self.jobs = self.home / "Job Search"
        self.job_source = self.package / "Job Search"
        shutil.copytree(ROOT / "Job Search", self.job_source)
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
        for args in [(), ("--check",), ("--guide",), ("--status",), ("--help",)]:
            self.call(*args)
        self.call("--unknown", ok=False)
        self.call("--setup", "extra", ok=False)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_keep_awake_script_stays_in_the_download(self):
        script = Path("scripts/clamshell-awake.sh")
        subprocess.run(["/bin/bash", "-n", ROOT / script], check=True)
        # Place a harmless substitute in the download to catch accidental execution.
        probe = self.package / script
        probe.parent.mkdir()
        probe.write_text('#!/bin/sh\ntouch "$HOME/ran-keep-awake"\n')
        probe.chmod(0o700)
        for mode in ("--guide", "--jobs", "--setup"):
            self.call(mode)
        self.assertFalse((self.home / "ran-keep-awake").exists())
        self.assertEqual(list(self.home.rglob(script.name)), [])

    def test_consent(self):
        for reply in ("", "no", "yesterday"):
            self.answer(reply)
            self.assertFalse(self.project.exists())
        self.assertIn("Calculator", self.answer("2\nyes"))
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


    def test_guided_job_selection(self):
        self.assertIn("Practice result.txt", self.answer("1\nno"))
        self.assertTrue(self.jobs.is_dir())
        self.assertFalse(self.project.exists())

    def test_jobs_allowlisted_copy(self):
        (self.job_source / "Source" / "private.txt").write_text("do not copy")
        (self.job_source / "profile.md").write_text("do not copy")
        (self.job_source / ".agents" / "local.md").write_text("do not copy")
        self.call("--jobs")
        expected = {
            'AGENTS.md', 'START HERE.txt', 'Practice.txt',
            'Applications/About.txt', 'Source/About.txt', 'Ready/About.txt',
            '.agents/skills/find-openings/SKILL.md',
            '.agents/skills/tailor-a-resume/SKILL.md',
            '.agents/skills/prepare-an-application/SKILL.md',
        }
        files = {str(f.relative_to(self.jobs)) for f in self.jobs.rglob("*") if f.is_file()}
        self.assertEqual(files, expected)
        self.assertEqual(set(self.home.iterdir()), {self.jobs})
        for path in [self.jobs, *self.jobs.rglob("*")]:
            self.assertEqual(path.stat().st_mode & 0o777, 0o700 if path.is_dir() else 0o600)
            if path.is_file():
                self.assertEqual(path.read_bytes(), (self.job_source / path.relative_to(self.jobs)).read_bytes())

    def test_resume_preserves_work(self):
        self.call("--jobs")
        profile = self.jobs / "profile.md"
        profile.write_text("personal profile")
        result = self.jobs / "Practice result.txt"
        result.write_text("private example")
        before = {f:f.stat().st_mtime_ns for f in self.jobs.rglob("*")}
        for args in ["--status", "--jobs", "--verify-jobs"]:
            message = self.call(args)
            self.assertNotIn("personal profile", message)
            self.assertNotIn("private example", message)
        self.assertEqual({f:f.stat().st_mtime_ns for f in self.jobs.rglob("*")}, before)
        self.assertEqual(profile.read_text(), "personal profile")
        self.assertEqual(result.read_text(), "private example")

    def test_changed_or_partial_job_target(self):
        self.call("--jobs")
        instructions = self.jobs / "AGENTS.md"
        instructions.write_text("my own instructions")
        self.call("--jobs", ok=False)
        self.assertEqual(instructions.read_text(), "my own instructions")
        (self.jobs / "Practice.txt").unlink()
        self.assertIn("incomplete", self.call("--status"))
        self.call("--jobs", ok=False)
        self.assertFalse((self.jobs / "Practice.txt").exists())

    def test_status_distinguishes_job_states_without_reading_private_files(self):
        self.assertIn("Job Search — not set up", self.call("--status"))
        self.call("--jobs")
        self.assertIn("Job Search — starter files found", self.call("--status"))
        result = self.jobs / "Practice result.txt"
        self.call("--verify-jobs", ok=False)
        result.touch()
        self.call("--verify-jobs", ok=False)
        result.unlink()
        result.symlink_to(self.jobs / "Practice.txt")
        self.call("--verify-jobs", ok=False)
        result.unlink()
        result.write_text("text")
        self.assertIn("Job Search — starter files and a nonempty result", self.call("--status"))

    def test_reject_linked_nested_source(self):
        tree = self.job_source / ".agents" / "skills"
        original = tree.rename(self.root / "skills")
        tree.symlink_to(original)
        self.call("--jobs", ok=False)
        self.assertFalse(self.jobs.exists())

    def test_reject_linked_nested_destination(self):
        self.call("--jobs")
        tree = self.jobs / ".agents"
        other = tree.rename(self.root / "other")
        tree.symlink_to(other)
        self.call("--jobs", ok=False)
        self.assertIn("incomplete", self.call("--status"))

    def test_both_jobs_and_picnic_are_independent(self):
        self.call("--jobs")
        self.call("--setup")
        (self.project / "Checklist.txt").write_text("test")
        self.call("--verify")
        self.call("--verify-jobs", ok=False)
        self.assertFalse((self.project / ".agents").exists())
        self.assertFalse((self.jobs / "Picnic.txt").exists())
