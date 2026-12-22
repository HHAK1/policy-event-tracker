import unittest
from study import compare, contrast, read, mean


class Voting(unittest.TestCase):
    def setUp(self):
        self.d = read()
        self.pre = range(2010, 2013)
        self.post = range(2015, 2018)

    def test_strict(self):
        s, r = compare(self.d, self.pre, self.post, common=True)
        self.assertEqual(len(r), 36)
        self.assertEqual(
            sorted(x["after"] - x["before"] for x in r if x["after"] != x["before"]),
            [-1, 1, 1],
        )

    def test_separating(self):
        s = [x for x in contrast(self.d) if x["peer"] == "FRA" and x["fixed_split"]]
        self.assertEqual(len(s), 13)
        self.assertEqual(sum(abs(x["difference"]) for x in s), 0)

    def test_moving_reference(self):
        def obs(y, v):
            return [str(y), "id", 0, "Title", [], v, None]

        d = (
            ["ARM", "RUS"],
            [obs(2010, "YY"), obs(2015, "YN"), obs(2010, "NY"), obs(2015, "YX")],
        )
        d[1][-2][3] = "B"
        d[1][-1][3] = "B"
        d[1].extend([obs(2010, "NN"), obs(2015, "YN")])
        for x in d[1][-2:]:
            x[3] = "C"
        s, r = compare(d, [2010], [2015])
        self.assertEqual(s["titles"], 2)
        self.assertEqual((s["arm"], s["peer_change"]), (-0.5, -0.5))

    def test_exact(self):
        for peer in ("FRA", "CHN", "USA", "RUS"):
            s, r = compare(self.d, self.pre, self.post, peer)
            self.assertAlmostEqual(s["arm"] + s["peer_change"], s["change"])
            self.assertAlmostEqual(s["change"], s["matched_post"] - s["matched_pre"])

    def test_duplicate(self):
        d = (self.d[0], list(self.d[1]))
        row = next(row for row in d[1] if row[1] == "A/RES/70/12")
        d[1].append(row)
        self.assertEqual(compare(d, self.pre, self.post, common=True)[0]["titles"], 35)
