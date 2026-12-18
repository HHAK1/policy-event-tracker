import copy
import json
import tempfile
import unittest
from pathlib import Path
from build_site import build
from statement_workbench import build as compile_drafts, verify, evaluate
from pair_review import digest

class StatementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.output=Path(build(cls.tmp.name))
        def load(name): return json.loads((cls.output/'data'/name).read_text(encoding='utf-8'))
        cls.packet=load('statement_review_packet.json')
        cls.drafts=load('statement_drafts.json')
        cls.inventory=load('speech_inventory.json')
        cls.raw=json.loads(Path('data/statement_drafts.json').read_text(encoding='utf-8'))
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_blind_and_development_only(self):
        items=verify(self.packet)
        self.assertEqual(len(items),18)
        for row in items.values():
            self.assertLess(row['publication_date'],'2024-01-01')
            self.assertFalse(set(row)&{'speaker','stance','speech_act','topic','target','proposition','conditions'})
        self.assertEqual(self.drafts['independent_review_count'],0)
        self.assertEqual(self.drafts['packet_id'],self.packet['packet_id'])
        self.assertEqual(set(items),set(self.drafts['labels']))
    def test_pairs_same_actor_target_actual_dates(self):
        labels=self.drafts['labels']
        self.assertGreater(len(self.drafts['candidate_pairs']),0)
        for p in self.drafts['candidate_pairs']:
            a,b=(labels[p[k]] for k in ('earlier','later'))
            self.assertEqual(a['speaker'],b['speaker'])
            self.assertEqual(a['target'],b['target'])
            self.assertLess(a['speech_date'],b['speech_date'])
    def test_reserve_rejected(self):
        raw=copy.deepcopy(self.raw)
        raw['drafts'][0]['source']=next(r['source'] for r in self.inventory['rows'] if r['publication_date']>='2024-01-01')
        with self.assertRaises(ValueError): compile_drafts(self.inventory,raw)
    def test_packet_tamper(self):
        p=copy.deepcopy(self.packet);p['items'][0]['anchor']='tampered'
        with self.assertRaises(ValueError): verify(p)
    def test_agreement_verified_only(self):
        ids=list(self.drafts['labels'])[:3]
        rows={i:dict(self.drafts['labels'][i],source_status='verified',review_notes='Synthetic test only') for i in ids}
        a={'schema':self.packet['schema'],'packet_id':self.packet['packet_id'],'reviewer_id':'A','label_origin':'human_reviewer','labels':rows}
        b=copy.deepcopy(a);b['reviewer_id']='B';b['labels'][ids[0]]['stance']='oppose';b['labels'][ids[1]]={'source_status':'unavailable','review_notes':'Synthetic test'}
        result=evaluate(self.packet,a,b)
        self.assertEqual(result['paired'],3);self.assertEqual(result['both_verified'],2)
        self.assertEqual(result['metrics']['stance']['paired'],2)
        self.assertIn(ids[0],result['metrics']['stance']['disagreement_ids'])
        with self.assertRaises(ValueError): evaluate(self.packet,a,a)
        b['label_origin']='AI-assisted'
        with self.assertRaises(ValueError): evaluate(self.packet,a,b)
    def test_website_linkage(self):
        for file in ('statements.html','statement-review.html','statements.js','statement-review.js'):
            self.assertTrue((self.output/file).is_file())
        self.assertIn('statements.html',(self.output/'index.html').read_text())
        self.assertNotIn('statement_drafts.json',(self.output/'statement-review.js').read_text())

if __name__=='__main__': unittest.main()
