import json
from pathlib import Path
import tempfile
import unittest
from build_site import build
from controlled_nlp import verify_report
class SiteNLPTests(unittest.TestCase):
    def test_build_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            verify_report(json.loads((out/'data/nlp_challenge.json').read_text()),
                          json.loads((out/'data/nlp_results.json').read_text()))
            self.assertNotIn('__VERSION__',(out/'nlp.html').read_text())
            self.assertIn('nlp.html',(out/'index.html').read_text())
            self.assertTrue((out/'nlp.js').is_file())
