import tempfile
import unittest
import json
from build_site import build
class LanguageTests(unittest.TestCase):
    def test_build(self):
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            html=(out/'index.html').read_text(encoding='utf-8')
            self.assertIn('id="language-hy"',html)
            self.assertIn('id="language-en"',html)
            self.assertTrue((out/'i18n.js').exists())
            self.assertIn('built_at',json.loads((out/'data/provenance.json').read_text()))
