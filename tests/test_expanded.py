import json, tempfile, unittest
from pathlib import Path
from producer import expanded_order
from storage import save_events, timeline
from analytics import summarize
class ExpandedTest(unittest.TestCase):
    def test_expanded(self):
        events=json.loads((Path(__file__).parents[1]/'data/expanded_events.json').read_text())
        self.assertEqual(len(events),12)
        self.assertTrue(all(e['source'].startswith('https://') for e in events))
        messages=expanded_order(events)
        self.assertEqual(len(messages),13)
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'test.db')
            save_events(messages,db)
            save_events(messages,db)
            rows=timeline(db)
            self.assertEqual(len(rows),12)
            self.assertEqual(summarize(rows)['adoption_to_force_days'],22)
            self.assertEqual([r[0] for r in rows],sorted(r[0] for r in rows))
