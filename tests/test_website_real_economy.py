import json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'site/real-economy-data.json').read_text())
P=json.loads((R/'site/business-panel-data.json').read_text())
class RealEconomyTest(unittest.TestCase):
    def test_source_dimensions(self):
        self.assertEqual(D['years'],list(range(2012,2026)))
        self.assertEqual(len(D['rows']),24)
        self.assertEqual(len([r for r in D['rows'] if len(r['code'])==1]),20)
        for r in D['rows']:
            self.assertEqual(len(r['nominal_mamd']),14)
            self.assertEqual(len(r['volume_yoy_index']),14)
            self.assertIsNone(r['volume_yoy_index'][0])
        self.assertEqual(len(D['lfs']['rows']),21)
        for i,t in enumerate(D['lfs']['total']):
            self.assertLessEqual(abs(sum(r[i] for r in D['lfs']['rows'].values())-t),0.4)
    def test_manufacturing_cross_source(self):
        r=next(r for r in D['rows'] if r['code']=='C')
        self.assertEqual(r['nominal_mamd'][-3:],[971959.8,1035418.2,1244016.9])
        self.assertEqual(r['volume_yoy_index'][-2:],[101.9,101.3])
        self.assertEqual(D['lfs']['rows']['C'],[114.9,121.5,113.9])
        self.assertAlmostEqual(r['volume_yoy_index'][-2]*r['volume_yoy_index'][-1]/100-100,3.2247)
        s=next(r for r in P['editions'][-1]['rows'] if r['code']=='C')
        self.assertAlmostEqual(s['va_mamd']/r['nominal_mamd'][-1],0.7721902331)
    def test_build(self):
        s=(R/'build_site.py').read_text()
        for a in ('real-economy-data.json','real-economy.js'):
            self.assertIn(a,s)
            self.assertTrue((R/'site'/a).exists())
if __name__=='__main__':unittest.main()
