from specificity import read, sample, delta, audit
from unittest import TestCase
from collections import Counter


class Coding(TestCase):
    def test_rules(self):
        self.assertEqual(delta("YYYAAA", "AAAAAA", "exact"), 1)
        self.assertEqual(delta("YYYAAA", "AAAAAA", "shared_yes_no"), 0)
        self.assertEqual(delta("YYYAAA", "AAAAAA", "ordinal"), 0.5)

    def test_filters(self):
        d = read()
        a = sample(*d)
        self.assertEqual(len(a), 36)
        rows = list(audit(d[0], a))
        for h, counts in [(3, (59, 24, 38)), (6, (28, 39, 0))]:
            x = [
                r["change"]
                for r in rows
                if r["titles"] >= 10 and r["screen_years"] == h
            ]
            self.assertEqual(
                (sum(i > 0 for i in x), x.count(0), sum(i < 0 for i in x)), counts
            )
