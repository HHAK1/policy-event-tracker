"""Verify four edition-level source snapshots, including known anomalies."""
import json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PANEL = json.loads((ROOT/'site/business-panel-data.json').read_text())
ED = {e['id']:e for e in PANEL['editions']}

class BusinessPanelTest(unittest.TestCase):
    def test_coverage_and_original_preserved(self):
        self.assertEqual(len(ED),4)
        self.assertEqual(PANEL['defaultEditions'],['2023-later','2024','2025'])
        self.assertEqual(sum(len(ED[k]['rows']) for k in PANEL['defaultEditions']),54)
        codes = {r['code'] for r in ED['2025']['rows']}
        for e in ED.values():
            self.assertEqual(len(e['rows']),18)
            self.assertEqual({r['code'] for r in e['rows']},codes)
            for a in e['audit']:
                k=a['field']
                self.assertAlmostEqual(sum(r[k] for r in e['rows'] if r[k] is not None)-e['total'][k],a['residual'],places=2)
                self.assertEqual(sum(r[k] is None for r in e['rows']),a['missing'])
                if (e['id'],k)!=('2023-original','turnover_mamd'):
                    self.assertLessEqual(abs(a['residual']),0.2)
        self.assertEqual(next(a['residual'] for a in ED['2023-original']['audit'] if a['field']=='turnover_mamd'),20945.6)
        self.assertEqual(ED['2023-later']['total']['entities'],129646)
        self.assertEqual(ED['2023-original']['total']['entities'],130089)
        self.assertEqual(ED['2023-later']['total']['persons'],569868)
        self.assertEqual(ED['2023-original']['total']['persons'],569972)
        self.assertEqual([r['code'] for r in ED['2024']['rows'] if r['fte']>r['employees']],['P','R'])
    def test_manufacturing(self):
        rows=[next(r for r in ED[k]['rows'] if r['code']=='C') for k in PANEL['defaultEditions']]
        self.assertEqual([r['persons'] for r in rows],[92965,96676,99046])
        self.assertEqual([round(100*r['tangible_mamd']/r['va_mamd'],2) for r in rows],[8.53,10.43,11.89])
        self.assertEqual([round(r['va_mamd']/r['persons'],2) for r in rows],[10.46,9.31,9.70])
    def test_assets(self):
        s=(ROOT/'build_site.py').read_text()
        for asset in ('business-panel-data.json','business-panel.js'):
            self.assertIn(asset,s);self.assertTrue((ROOT/'site'/asset).is_file())
if __name__=='__main__': unittest.main()
