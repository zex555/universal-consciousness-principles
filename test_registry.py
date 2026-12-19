import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class Registry(unittest.TestCase):
    def test_links_ids_and_checks(self):
        data = json.loads((ROOT / 'registry.json').read_text(encoding='utf8'))
        self.assertTrue((ROOT / data['sources']).is_file())
        rows = data['principles']
        ids = [r['id'] for r in rows]
        self.assertEqual(len(set(ids)), len(ids))
        for name in ('PRINCIPLES.md', 'AUDIT.md'):
            text = (ROOT / name).read_text(encoding='utf8')
            self.assertEqual(ids, re.findall(r'^## (UP-\d{3}) ', text, re.M))
        for r in rows:
            for paths in r['versions'].values():
                for path in paths:
                    self.assertIn(r['id'], (ROOT / path).read_text(encoding='utf8'))
            loader = unittest.TestLoader()
            self.assertEqual(loader.loadTestsFromName(r['test']).countTestCases(), 1)
            self.assertFalse(loader.errors)
        for md in ROOT.glob('*.md'):
            for link in re.findall(r'\]\(([^)]+)\)', md.read_text(encoding='utf8')):
                if not link.startswith('https://'):
                    self.assertTrue((ROOT / link).is_file(), link)
