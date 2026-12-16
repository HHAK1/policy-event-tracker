import json
import tempfile
import unittest
from pathlib import Path
from research import load_research
from storage import save_events
from build_site import build

class WebsiteSnapshotTests(unittest.TestCase):
    def test_exact_match_gate(self):
        rows=load_research()
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);db=base/'events.db'
            save_events([rows[0],dict(rows[1],title='Changed text'),dict(rows[2],event_id='unreviewed')],db)
            out=build(base/'site',db)
            published=json.loads((out/'data/research_events.json').read_text())
            self.assertEqual(published,[rows[0]])
            info=json.loads((out/'data/provenance.json').read_text())
            self.assertEqual(info['matched'],1)
            self.assertEqual(info['excluded'],2)
            self.assertTrue((out/'compare.js').exists())
    def test_no_database(self):
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            self.assertEqual(json.loads((out/'data/provenance.json').read_text())['mode'],'repository_snapshot')
    def test_no_matches(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);db=base/'events.db'
            save_events([dict(load_research()[0],event_id='other')],db)
            with self.assertRaises(ValueError):
                build(base/'site',db)
