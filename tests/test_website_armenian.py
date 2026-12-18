import copy
import csv
import json
from pathlib import Path
import tempfile
import unittest
from build_site import build
import armenian_ml as ml

class ArmenianTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.out=Path(build(cls.tmp.name))/'data'
        cls.data=ml.read('data/armenian_statement_pilot.json')
        cls.report=ml.read(cls.out/'armenian_ml_results.json')
        cls.inventory=ml.read(cls.out/'speech_inventory.json')
        cls.packet=ml.read(cls.out/'armenian_review_packet.json')
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_blind_packet_coverage(self):
        self.assertEqual(len(self.packet['items']),49)
        self.assertEqual(len({r['source'] for r in self.packet['items']}),23)
        for r in self.packet['items']:
            self.assertLess(r['publication_date'],ml.CUTOFF)
            self.assertEqual(r['language'],'hy')
            self.assertFalse(set(r)&{'speaker','stance','speech_act','paraphrase_hy','scope'})
            self.assertTrue(r['target_hy'])
    def test_queue_not_annotations(self):
        with (self.out/'statement_discovery_queue.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),525);self.assertEqual(len({r['source'] for r in rows}),175)
        self.assertEqual(len({r['discovery_slot'] for r in rows}),525)
        self.assertTrue(all(r['publication_date']<ml.CUTOFF and not r['anchor'] and not r['stance'] for r in rows))
    def test_reserve_excluded(self):
        d=copy.deepcopy(self.data)
        d['rows'][0]['source']=next(r['source'] for r in self.inventory['rows'] if r['publication_date']>=ml.CUTOFF and r['language']=='hy')
        with self.assertRaises(ValueError):ml.validate(d,self.inventory)
    def test_folds_independent(self):
        rows={r['statement_id']:r for r in self.report['contexts']}
        groups=ml.grouped_docs(list(rows.values()))
        for f in self.report['folds']:
            a,b=f['train_ids'],f['test_ids']
            self.assertTrue(a and b)
            self.assertFalse(set(a)&set(b));self.assertFalse({groups[i] for i in a}&{groups[i] for i in b})
            if f['regime']=='target_held_out':self.assertFalse({rows[i]['target_id'] for i in a}&{rows[i]['target_id'] for i in b})
            if f['regime']=='speaker_held_out':self.assertFalse({rows[i]['speaker'] for i in a}&{rows[i]['speaker'] for i in b})
            if f['regime']=='temporal_2023':
                self.assertTrue(all(rows[i]['publication_date']<'2023-01-01' for i in a))
                self.assertTrue(all(rows[i]['publication_date']>='2023-01-01' for i in b))
    def test_report_and_tamper(self):
        self.assertEqual(ml.verify_report(self.data,self.inventory,self.report),self.report)
        r=copy.deepcopy(self.report);r['metrics'][0]['macro_f1']=.999
        with self.assertRaises(ValueError):ml.verify_report(self.data,self.inventory,r)
        r=copy.deepcopy(self.report);r['folds'][0]['train_ids'].append(r['folds'][0]['test_ids'][0])
        with self.assertRaises(ValueError):ml.verify_report(self.data,self.inventory,r)
    def test_anchor_context(self):
        self.assertIn('հիմնական միտք',ml.anchor_context('Մեկ։ Սա հիմնական միտքն է։ Այլ։','հիմնական միտք'))
        with self.assertRaises(ValueError):ml.anchor_context('նույն նույն','նույն')
        with self.assertRaises(ValueError):ml.anchor_context('ոչինչ','այլ')
    def test_csv_agreement(self):
        with (self.out/'armenian_review_template.csv').open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f);fields=reader.fieldnames;items=list(reader)
        paths=[Path(self.tmp.name)/('sample-'+n+'.csv') for n in ('a','b')]
        for p,n,stance in zip(paths,('A','B'),('support','oppose')):
            item=dict(items[0],reviewer_id=n,source_status='verified',speaker='Synthetic test identity',stance=stance,speech_act='normative_position',proposition='Synthetic test',conditions='Synthetic test',review_notes='Testing only')
            with p.open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerow(item)
        r=ml.evaluate_csv(self.packet,*paths)
        self.assertEqual(r['both_verified'],1);self.assertEqual(r['stance']['raw_agreement'],0.0)
        with self.assertRaises(ValueError):ml.evaluate_csv(self.packet,paths[0],paths[0])
    def test_site_connectivity(self):
        root=self.out.parent
        self.assertIn('armenian-research.html',(root/'index.html').read_text())
        self.assertTrue((root/'armenian-research.js').is_file())
        self.assertEqual(ml.read(self.out/'armenian_summary.json')['discovery_slots'],525)
        for r in self.report['contexts']:self.assertNotIn('text',r);self.assertNotIn('context',r)
