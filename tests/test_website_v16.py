import copy,csv,tempfile,unittest
from pathlib import Path
from armenian_ml import read
from build_site import build
from fiscal_audit import compile_fiscal
from fiscal_replay import observations,ingest,as_of,replay
from context_challenge import validate_report,compile_design
from evidence_register import compile_register
ROOT=Path(__file__).resolve().parents[1]
class V16Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.out=build(cls.tmp.name)
        cls.data=read(ROOT/'data/armenian_statement_pilot.json')
        cls.inv=read(cls.out/'data/speech_inventory.json')
        cls.spec=read(ROOT/'data/stance_contrast_spec.json')
        cls.controls=read(ROOT/'data/cross_context_spec.json')
        cls.report=read(ROOT/'data/cross_context_results.json')
        cls.matched=read(ROOT/'data/matched_encoder_audit.json')
        cls.raw=read(ROOT/'data/fiscal_revenue_vintages.json')
        cls.fiscal=read(cls.out/'data/fiscal_audit.json')
        cls.cross=read(cls.out/'data/cross_context_audit.json')
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def verify(self,r):return validate_report(self.data,self.inv,self.spec,self.controls,r,self.matched)
    def test_exact_fiscal_values(self):
        r=next(r for r in self.fiscal['rows'] if r['year']==2019 and r['category']=='tax_duties')
        self.assertEqual((r['actual_minus_original_billion'],r['actual_minus_revised_billion']),('62.4401568','-24.3655011'))
        self.assertEqual(self.fiscal['observations'],36)
    def test_forecast_scope(self):
        rs=self.fiscal['forecast']['alternatives'];self.assertEqual(sum(r['within_rounding'] for r in rs),1)
        self.assertEqual(sum(r['eligible_forecast_interpretation'] for r in rs),2)
        self.assertEqual(next(r['actual_increment_billion'] for r in rs if r['category']=='total' and r['baseline']=='original'),'69.0257945')
    def test_reject_bad_components(self):
        r=copy.deepcopy(self.raw);r['years'][0]['values']['grants']['actual']='1'
        with self.assertRaises(ValueError):compile_fiscal(r,self.data)
    def test_reject_future_leak(self):
        r=copy.deepcopy(self.raw);r['years'][0]['source']['document_date']='2018-01-01'
        with self.assertRaises(ValueError):compile_fiscal(r,self.data)
    def test_control_bijection(self):
        d=self.cross['design']['examples'];self.assertEqual(len(d),76)
        for sid in {r['block_id'] for r in d}:
            xs=[r for r in d if r['block_id']==sid];self.assertEqual(len(xs),4)
            self.assertEqual({r['target_hy'] for r in xs if r['role']=='matched'},{r['target_hy'] for r in xs if r['role']=='mismatch'})
            self.assertEqual(sum(r['expected']=='insufficient_context' for r in xs),2)
        self.assertEqual({r['premise_id'] for r in d if r['role']=='matched'},{r['premise_id'] for r in d if r['role']=='mismatch'})
    def test_reject_control_self(self):
        r=copy.deepcopy(self.controls);k=next(iter(r['controls']));r['controls'][k]=k
        with self.assertRaises(ValueError):compile_design(self.data,self.inv,self.spec,r)
    def test_source_leakage(self):
        r=copy.deepcopy(self.report);r['folds'][0]['train_blocks'].append(r['folds'][0]['test_blocks'][0])
        with self.assertRaises(ValueError):self.verify(r)
    def test_source_hash(self):
        r=copy.deepcopy(self.report);r['contexts'][0]['context_sha256']='x'*64
        with self.assertRaises(ValueError):self.verify(r)
    def test_missing_prediction(self):
        r=copy.deepcopy(self.report);r['predictions'].pop()
        with self.assertRaises(ValueError):self.verify(r)
    def test_probability_tampering(self):
        r=copy.deepcopy(self.report);next(p for p in r['predictions'] if 'probabilities' in p)['probabilities']['support']=2
        with self.assertRaises(ValueError):self.verify(r)
    def test_factual_metrics(self):
        ms={m['method']:m for m in self.cross['metrics'] if m['regime']=='zero_shot'}
        self.assertAlmostEqual(ms['mdeberta']['full_block_accuracy'],12/19)
        self.assertAlmostEqual(ms['minilm']['full_block_accuracy'],5/19)
        self.assertTrue(all(m['full_block_accuracy']==0 for m in self.cross['metrics'] if m['method'] in ('text_only','target_only','majority')))
        self.assertAlmostEqual(ms['mdeberta']['false_position_rate'],6/38)
    def test_blind_review(self):
        with (self.out/'data/cross_context_review.csv').open(encoding='utf-8-sig',newline='') as f:r=list(csv.DictReader(f))
        self.assertEqual(len(r),76);self.assertEqual(len({x['review_id'] for x in r}),76)
        self.assertTrue(all(not x['stance'] for x in r));self.assertFalse({'expected','predicted','role','block_id'} & set(r[0]))
    def test_documentary_case_links(self):
        d=read(self.out/'data/evidence_register.json');cases={c['id']:c for c in d['cases']}
        self.assertEqual(cases['election-quality-2017']['assessment']['status'],'mixed_outcome_reported')
        self.assertEqual(cases['eaeu-council-hosting-2020']['assessment']['status'],'completion_documented')
        r=read(self.out/'data/position_ledger.json');self.assertEqual(sum(bool(x['fiscal_id']) for x in r['queue']),1)
    def test_observer_gate(self):
        r=read(ROOT/'data/evidence_register.json');c=next(c for c in r['cases'] if c['id']=='election-quality-2017');c['evidence'][0]['role']='same_party'
        with self.assertRaises(ValueError):compile_register(r)
    def test_replay_as_of_and_immutability(self):
        with tempfile.TemporaryDirectory() as path:
            db=Path(path)/'test.db';r=replay(db,self.fiscal)
            self.assertEqual((r['raw_messages'],r['unique_observations']),(40,36))
            self.assertEqual([x['observations'] for x in r['cutoffs']],[0,12,24,36])
            ev=observations(self.fiscal)[0];bad=dict(ev,value_thousand_amd='0')
            with self.assertRaises(ValueError):ingest(db,[bad])
            self.assertEqual(len(as_of(db,'2021-12-31')),36)
    def test_page(self):
        self.assertIn('fiscal-research.html',(self.out/'index.html').read_text())
        self.assertIn('location.replace("fiscal-research.html"',(self.out/'research-v16.html').read_text())
        self.assertNotIn('__VERSION__',(self.out/'fiscal-research.html').read_text())
if __name__=='__main__':unittest.main()
