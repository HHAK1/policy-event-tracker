"""Integrity checks for the public derived sector data, without network."""
import json
import re
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'site'
class SectorDeskTest(unittest.TestCase):
    def test_accounting_coverage(self):
        d=json.loads((SITE/'sector-desk-data.json').read_text())
        rows=d['records']
        self.assertEqual(len(rows),297)
        self.assertEqual(len({(r['year'],r['sector']) for r in rows}),297)
        for year in range(2017,2026):
            sub=[r for r in rows if r['year']==year]
            self.assertEqual(len(sub),33)
            self.assertEqual(sum(r['jobs'] is not None for r in sub),13)
            for r in sub:
                self.assertIn(r['sector'],d['names'])
                self.assertAlmostEqual(r['dva']+r['imports']+r['tax'],1,places=8)
                self.assertAlmostEqual(sum(v for _,v in r['upstream'])+r['upstream_rest'], r['other'], places=8)
                self.assertAlmostEqual(sum(v for _,v in r['import_products'])+r['import_rest'], r['imports'], places=8)
                self.assertGreaterEqual(r['dva']+1e-10,r['other'])
                for k,v in r['upstream']+r['import_products']:
                    self.assertIn(k,d['names'])
                    self.assertGreater(v,0)
        self.assertEqual(sum(r['jobs'] or 0 for r in rows if r['year']==2025),87990)
    def test_reconciles_previous_public_snapshot(self):
        d=json.loads((SITE/'sector-desk-data.json').read_text())
        h=(SITE/'productive-autonomy.html').read_text()
        previous=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',h,re.S).group(1))['industry']
        rows={d['names'][r['sector']]:r for r in d['records'] if r['year']==2025}
        for old in previous:
            r=rows[old['industry']]
            self.assertAlmostEqual(r['dva'],old['dva_per_dollar'],places=9)
            self.assertEqual(r['jobs'],old['observed_industrial_employees'])
            self.assertAlmostEqual(r['ratio'],old['adb_armstat_output_ratio'],places=9)
        b=(ROOT/'build_site.py').read_text()
        for asset in ('sector-desk-data.json','sector-desk.html','sector-desk.css','sector-desk.js'):
            self.assertIn("'"+asset+"'",b)
if __name__=='__main__':unittest.main()
