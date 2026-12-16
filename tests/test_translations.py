import json
import tempfile
import unittest
from build_site import build
class TranslationTests(unittest.TestCase):
    def test_all_records_translated(self):
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            t=json.loads((out/'data/translations.json').read_text(encoding='utf-8'))
            for name in ('historical_comparison.json','research_events.json'):
                for row in json.loads((out/'data'/name).read_text(encoding='utf-8')):
                    self.assertTrue(t['descriptions'][row.get('id') or row.get('event_id')])
                    self.assertTrue(t['actors'][row.get('actor') or row.get('publisher')])
            self.assertNotIn('__VERSION__',(out/'index.html').read_text())
