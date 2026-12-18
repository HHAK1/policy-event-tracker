import copy,csv,tempfile,unittest
from pathlib import Path
from armenian_ml import read
from build_site import build
from validation_lab import compile_audit,compile_contrast_audit
from position_ledger import compile_ledger
from evidence_register import compile_register

ROOT=Path(__file__).resolve().parents[1]
class ValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.out=build(cls.tmp.name)
        cls.data=read(ROOT/'data/armenian_statement_pilot.json')
        cls.inventory=read(cls.out/'data/speech_inventory.json')
        cls.matched=read(ROOT/'data/matched_encoder_audit.json')
        cls.spec=read(ROOT/'data/stance_contrast_spec.json')
        cls.report=read(ROOT/'data/stance_contrast_results.json')
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_matched_results(self):
        r=compile_audit(self.data,self.inventory,self.matched)
        self.assertEqual((r['matched'],r['total']),(48,49))
        scores={(r['regime'],r['method']):r['macro_f1'] for r in r['metrics']}
        self.assertGreater(scores['document_held_out','e5_balanced_logreg'],scores['document_held_out','balanced_char_target_text'])
        self.assertLess(scores['speaker_held_out','e5_balanced_logreg'],scores['speaker_held_out','balanced_char_target_text'])
    def test_matched_provenance(self):
        r=copy.deepcopy(self.matched);r['contexts'][0]['locator']='paragraph 999'
        with self.assertRaises(ValueError):compile_audit(self.data,self.inventory,r)
    def test_matched_prediction_completeness(self):
        r=copy.deepcopy(self.matched);r['predictions'].pop()
        with self.assertRaises(ValueError):compile_audit(self.data,self.inventory,r)
    def test_contrast_control_and_orientation(self):
        r=compile_contrast_audit(self.data,self.inventory,self.spec,self.report,self.matched)
        self.assertEqual(r['matched'],19)
        scores={(m['regime'],m['method']):m for m in r['metrics']}
        self.assertEqual(scores['target_held_out','text_only']['pair_accuracy'],0)
        self.assertEqual(scores['target_held_out','target_only']['balanced_pair_accuracy'],.5)
        self.assertAlmostEqual(scores['target_held_out','nli_zero_shot']['pair_accuracy'],17/19)
        self.assertAlmostEqual(scores['target_held_out','nli_zero_shot']['coverage'],36/38)
        self.assertAlmostEqual(scores['target_held_out','nli_zero_shot']['balanced_pair_accuracy'],(13/14+4/5)/2)
    def test_contrast_reject_fold_leakage(self):
        r=copy.deepcopy(self.report);r['folds'][0]['train_ids'].append(r['folds'][0]['test_ids'][0])
        with self.assertRaises(ValueError):compile_contrast_audit(self.data,self.inventory,self.spec,r,self.matched)
    def test_contrast_reject_metric_tampering(self):
        r=copy.deepcopy(self.report);r['metrics'][0]['pair_accuracy']=1
        with self.assertRaises(ValueError):compile_contrast_audit(self.data,self.inventory,self.spec,r,self.matched)
    def test_contrast_original_hash(self):
        r=copy.deepcopy(self.report);r['contexts'][0]['context_sha256']='0'*64
        with self.assertRaises(ValueError):compile_contrast_audit(self.data,self.inventory,self.spec,r,self.matched)
    def test_ledger(self):
        r=read(self.out/'data/position_ledger.json')
        self.assertEqual((len(r['pairs']),len(r['queue'])),(13,18))
        self.assertEqual(sum(bool(x['case_id']) for x in r['queue']),3)
        self.assertTrue(all(x['case_limit'] for x in r['queue'] if x['case_id']))
        self.assertEqual(sum(x['relation']=='aligned_in_scope' for x in r['pairs']),2)
        self.assertTrue(all(x['a']['family']!=x['b']['family'] and x['a']['publication_date']<x['b']['publication_date'] for x in r['pairs']))
        self.assertTrue(all(x['publication_date']<'2024-01-01' for x in r['queue']))
    def test_ledger_act_gate(self):
        a=read(ROOT/'data/position_comparisons.json');a['rows'][1]['relation']='aligned_in_scope'
        with self.assertRaises(ValueError):compile_ledger(self.data,self.inventory,a,compile_register(read(ROOT/'data/evidence_register.json')))
    def test_new_domestic_cases(self):
        d=read(self.out/'data/evidence_register.json');cases={c['id']:c for c in d['cases']}
        self.assertEqual(cases['real-gdp-2012']['assessment']['status'],'supported')
        self.assertEqual(cases['constitution-adoption-date']['assessment']['status'],'supported')
        self.assertEqual(cases['teacher-pay-september-2019']['assessment']['status'],'progress_documented')
        self.assertEqual(cases['teacher-pay-september-2019']['assessment']['timing'],'deadline_passed_unresolved')
    def test_blind_template(self):
        with (self.out/'data/contrast_review_template.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),38)
        self.assertTrue(all(not r['stance'] and not r['scope'] and not r['review_notes'] for r in rows))
        self.assertNotIn('predicted',rows[0]);self.assertNotIn('expected',rows[0])
    def test_page(self):
        self.assertIn('validation.html',(self.out/'index.html').read_text())
        self.assertNotIn('__VERSION__',(self.out/'validation.html').read_text())
        self.assertTrue((self.out/'validation.js').exists())

if __name__=='__main__':unittest.main()
