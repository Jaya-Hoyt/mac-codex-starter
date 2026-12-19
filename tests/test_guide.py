"""Check the path from the public README to the files a person actually uses."""
import json
import re
import shlex
import subprocess
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = 'https://github.com/Jaya-Hoyt/mac-codex-starter'


class GuideTest(unittest.TestCase):
    def test_instructions_at_both_entry_points(self):
        for name in ['README.md', 'SKYDIVE.md']:
            with self.subTest(name=name):
                doc = (ROOT / name).read_text()
                self.assertIn(f'Use {PUBLIC} to set up my Mac.', doc[:400])
                self.assertIn(f'{PUBLIC}/archive/refs/heads/main.zip', doc)
                self.assertIn('Continue my setup', doc)
                for folder, source in [('Job Search', 'Practice.txt'),
                                       ('My First Codex Project', 'Picnic.txt')]:
                    self.assertIn(folder, doc)
                    self.assertIn(source, doc)
                    self.assertTrue((ROOT / folder / source).is_file())

    def test_documents_link_to_real_files_and_sections(self):
        for guide in ROOT.glob('*.md'):
            for target in re.findall(r'\]\(([^)]+)\)', guide.read_text()):
                if target.startswith('https://'):
                    continue
                with self.subTest(doc=guide.name, target=target):
                    name, _, fragment = target.partition('#')
                    path = ROOT / unquote(name) if name else guide
                    self.assertTrue(path.is_file())
                    if fragment:
                        titles = re.findall(r'^#+ (.+)$', path.read_text(), re.MULTILINE)
                        ids = [re.sub('[^a-z0-9 -]', '', title.lower()).replace(' ', '-')
                               for title in titles]
                        self.assertIn(fragment, ids)

    def test_guide_commands_are_available(self):
        launcher = (ROOT / 'Start.command').read_text()
        flags = set(re.findall(r'^Start\.command (--[a-z-]+)', launcher, re.MULTILINE))
        for guide in ROOT.glob('*.md'):
            examples = set(re.findall(r'\./Start\.command (--[a-z-]+)', guide.read_text()))
            self.assertFalse(examples - flags, guide.name)

    def test_practice_answers_match(self):
        practice = (ROOT / 'Job Search/Practice.txt').read_text()
        self.assertIn('Bluebird Book Fair', practice)
        self.assertIn('12 volunteers', practice)
        self.assertIn('no information', practice)
        picnic = (ROOT / 'My First Codex Project/Picnic.txt').read_text()
        self.assertEqual(picnic.casefold().count('blanket'), 2)

    def test_optional_date_example_is_documentation_only(self):
        example = (ROOT / "GUIDANCE.md").read_text().split("```json\n")[1].split("```")[0]
        hook = json.loads(example)["hooks"]["SessionStart"][0]["hooks"][0]
        cmd = shlex.split(hook["command"])
        self.assertEqual(cmd, ["/bin/date", "+Today on this Mac is %Y-%m-%d. "
                              "Verify live job postings before recommending them."])
        result = subprocess.check_output(cmd, text=True, timeout=3)
        self.assertRegex(result, r"^Today on this Mac is \d{4}-\d{2}-\d{2}\.")
        for folder in ["Job Search", "My First Codex Project"]:
            self.assertFalse((ROOT / folder / ".codex").exists())
