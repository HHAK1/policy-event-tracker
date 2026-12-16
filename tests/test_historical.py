import unittest
from historical import load_history,summary,period_of,interval
class HistoricalTests(unittest.TestCase):
    def test_counts_and_boundaries(self):
        rows=load_history()
        self.assertEqual(len(rows),29)
        self.assertEqual(len({r['id'] for r in rows}),29)
        self.assertEqual(sum(sum(c.values()) for c in summary(rows).values()),29)
        self.assertEqual(period_of('2018-05-08'),'prewar')
        self.assertEqual(period_of('2020-11-10'),'postwar')
        self.assertEqual(period_of('2023-09-19'),'artsakh_crisis')
    def test_intervals(self):
        rows=load_history()
        self.assertEqual(interval(rows,'hist-002','hist-003'),18)
        self.assertEqual(interval(rows,'hist-023','hist-024'),63)
        self.assertEqual(interval(rows,'hist-025','hist-026'),3)
        with self.assertRaises(ValueError):
            interval(rows,'hist-001','hist-006')
