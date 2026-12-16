import json
import tempfile
import unittest
from pathlib import Path
from build_site import build
class WebsiteTests(unittest.TestCase):
    def test_build(self):
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            for name in ('index.html','style.css','app.js'):
                self.assertTrue((out/name).is_file())
            for name in ('historical_comparison.json','research_events.json'):
                rows=json.loads((out/'data'/name).read_text(encoding='utf-8'))
                self.assertTrue(rows)
                self.assertTrue(all(r['source'].startswith('https://') for r in rows))
            self.assertIn('Static snapshot', (out/'index.html').read_text(encoding='utf-8'))
