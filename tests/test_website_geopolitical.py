import json,unittest,subprocess
from pathlib import Path
from trade_network import read,verify,compile_year
from geopolitical_attention import hits,compile_attention
ROOT=Path(__file__).resolve().parents[1]
def row(lang,head,day='2025-01-01',slug='Example'):
    return {'source':f'https://www.primeminister.am/{lang}/press-release/item/{day.replace("-","/")}/{slug}/',
            'language':lang,'office':'pm','section':'press-release','publication_date':day,'headline':head,
            'text_origin':'anchor','tone':None,'period':'recent'}
class GeopoliticalTests(unittest.TestCase):
    def test_retained_trade(self):
        p=read(ROOT/'data/trade_network.json.gz')
        self.assertTrue(verify(p));self.assertEqual(sum(r['count'] for r in p['years'].values()),4811)
        self.assertEqual(sum(r['status']=='retained' for r in p['years'].values()),18)
    def test_bad_limit_and_error(self):
        for d in [{'error':'bad'},{'count':1,'data':[]},{'count':500,'data':[{}]*500}]:
            with self.assertRaises(ValueError):compile_year(2025,json.dumps(d).encode())
    def test_lexical(self):
        self.assertEqual(hits('Russia and France welcome Armenia','en'),{'RUS','FRA'})
        self.assertEqual(hits('Հայաստանի և Իրանի հարաբերությունները','hy'),{'IRN'})
        self.assertNotIn('IRN',hits('նա իրան ասաց','hy'))
        self.assertNotIn('IND',hits('Indianapolis','en'))
    def test_family_dedup(self):
        rows=[row('en','Prime Minister visits France'),row('hy','Հայաստանի և Ֆրանսիայի համագործակցությունը'),row('en','Armenia and Georgia',slug='Second')]
        p=compile_attention(rows);y=p['years']['2025']
        self.assertEqual(y['families'],2);self.assertEqual(y['paired'],1)
        self.assertEqual(y['counts']['FRA'],1);self.assertEqual(y['counts']['GEO'],1)
        self.assertEqual(y['counts']['ARE'],0);self.assertEqual(len(y['examples']['FRA']),1)
    def test_milestones(self):
        p=json.loads((ROOT/'data/geopolitical_milestones.json').read_text())
        self.assertEqual(p['schema'],'apw-geopolitical-milestones-v1')
        ds=[r['date'] for r in p['events']];self.assertEqual(ds,sorted(ds))
        self.assertTrue(all(x['source'].startswith('https://') and x['en'] and x['hy'] for x in p['events']))
    def test_wiring(self):
        self.assertIn('geopolitical-ui.js',(ROOT/'site/index.html').read_text())
        subprocess.run(['node',str(ROOT/'tests/test_geopolitical.cjs')],check=True)
