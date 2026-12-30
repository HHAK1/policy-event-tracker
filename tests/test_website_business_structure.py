"""Reconcile source totals and preserve reporting semantics, independent of browser."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "site/business-structure-data.json").read_text())

class BusinessStructureTest(unittest.TestCase):
    def test_published_totals(self):
        rows = DATA["rows"]
        self.assertEqual(len(rows), 18)
        self.assertEqual(len({r["code"] for r in rows}), 18)
        for key, expected in DATA["total"].items():
            # Missing entries are excluded from this reconciliation, never imputed.
            self.assertAlmostEqual(sum(r[key] for r in rows if r[key] is not None), expected, places=3, msg=key)
        self.assertEqual(DATA["total"]["persons"], 633950)
        self.assertEqual(DATA["total"]["employees"], 569189)
        self.assertEqual(DATA["total"]["va_mamd"], 7417803.7)
        self.assertEqual(DATA["total"]["tangible_mamd"], 452074.8)

    def test_reporting_semantics(self):
        rows = {r["code"]: r for r in DATA["rows"]}
        self.assertEqual([k for k,r in rows.items() if r["tangible_mamd"] is not None and r["tangible_mamd"] < 0], ["E","K","R"])
        self.assertIsNone(rows["S95"]["tangible_mamd"])
        self.assertIsNone(rows["S96"]["tangible_mamd"])
        self.assertIsNone(rows["K"]["intangible_mamd"])
        self.assertEqual(rows["C"]["employees"], 94174)
        self.assertEqual(rows["J"]["wages_thousand"], 624485011.9)
        for r in rows.values():
            self.assertGreaterEqual(r["persons"], r["employees"])
            self.assertGreaterEqual(r["employees"], r["fte"])
            self.assertAlmostEqual(r["wages_thousand"]+r["social_thousand"],r["labour_cost_thousand"], places=2)

    def test_assets_and_navigation(self):
        build = (ROOT / "build_site.py").read_text()
        for asset in ("business-structure.html","business-structure.css","business-structure.js","business-structure-data.json"):
            self.assertIn(asset,build)
            self.assertTrue((ROOT/"site"/asset).exists())
        for page in ("index.html","economy-desk.html","sector-desk.html","catalogue.html","workspace.js"):
            self.assertIn("business-structure.html",(ROOT/"site"/page).read_text())

if __name__ == "__main__":
    unittest.main()
