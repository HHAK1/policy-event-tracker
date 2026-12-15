import json
import tempfile
import unittest
from pathlib import Path
from producer import replay_order
from storage import save_events, timeline

class DemoTest(unittest.TestCase):
    def test_out_of_order_duplicate_and_replay(self):
        events = json.loads((Path(__file__).parents[1] / 'data/events.json').read_text())
        messages = replay_order(events)
        self.assertEqual(len(messages), 5)
        with tempfile.TemporaryDirectory() as temp:
            db = str(Path(temp) / 'test.db')
            for i, event in enumerate(messages):
                save_events([event], db)
                self.assertEqual(len(timeline(db)), min(i + 1, 4))
            save_events(messages, db)
            self.assertEqual(len(timeline(db)), 4)
            self.assertEqual([r[0] for r in timeline(db)], sorted(e['event_date'] for e in events))

if __name__ == '__main__':
    unittest.main()
