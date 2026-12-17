import copy
import json
import unittest
from pathlib import Path
from pair_review import SCHEMA, evaluate, verify_pool, validate_review, validate_label, agreement, make_pool, digest
from build_site import build
import tempfile

ROOT = Path(__file__).resolve().parents[1]

class PairReviewTests(unittest.TestCase):
    def setUp(self):
        self.pool = json.loads((ROOT/'data/pair_review_pool.json').read_text())
        self.ids = list(verify_pool(self.pool))
        self.base = dict(same_actor='yes', same_proposition='yes', same_scope='yes',
                         relation='position_shift', rationale='Synthetic fixture only')
        for side, dt, stance in [('earlier','2020-01-01','support'),('later','2021-01-01','oppose')]:
            self.base.update({side+'_source_status':'verified',side+'_speaker':'Example speaker',
                              side+'_speech_date':dt,side+'_proposition':'Example proposition',
                              side+'_context':'Example context',side+'_stance':stance,side+'_act':'normative_position'})
    def review(self, reviewer, labels):
        return dict(schema=SCHEMA,packet_id=self.pool['packet_id'],reviewer_id=reviewer,labels=labels)
    def test_frozen_sample(self):
        self.assertEqual(len(self.ids),60)
        self.assertEqual(sum(p['language']=='hy' for p in self.pool['pairs']),30)
        for p in self.pool['pairs']:
            self.assertEqual(set(p),{'pair_id','language','topic','earlier','later'})
            for s in ('earlier','later'):
                self.assertIn('selector',p[s])
                self.assertNotIn('text',p[s])
                self.assertNotIn('similarity', p[s])
    def test_no_annotations_yields_no_metrics(self):
        r=evaluate(self.pool,self.review('a',{}),self.review('b',{}))
        self.assertEqual(r['paired'],0)
        self.assertIsNone(r['metrics']['relation']['kappa'])
        self.assertIsNone(r['metrics']['relation']['raw_agreement'])
    def test_agreement_and_incomplete(self):
        a,b,c=self.ids[:3]
        other=dict(self.base,relation='consistent')
        result=evaluate(self.pool,self.review('a',{a:self.base,b:other,c:self.base}),
                        self.review('b',{a:self.base,b:self.base}))
        self.assertEqual(result['paired'],2)
        self.assertEqual(result['completed_a'],3)
        self.assertEqual(result['metrics']['relation']['raw_agreement'],.5)
        self.assertEqual(result['metrics']['relation']['kappa'],0)
        self.assertEqual(result['metrics']['relation']['disagreement_ids'],[b])
    def test_incomplete_or_bad_gate(self):
        for label in (dict(self.base,same_scope='unclear'),dict(self.base,earlier_source_status='unavailable'),
                      dict(self.base,later_speaker='Other person'),dict(self.base,later_speech_date=''),
                      dict(self.base,later_speech_date='2019-01-01'),dict(self.base,relation='incompatible_claims'),
                      dict(self.base,earlier_stance='unclear'),dict(self.base,rationale='')):
            with self.assertRaises(ValueError):validate_label(label)
        validate_label(dict(self.base,relation='insufficient_evidence',earlier_source_status='unavailable',same_actor='unclear'))
        validate_label(dict(self.base,relation='not_comparable',same_actor='no'))
    def test_unknown_id_and_same_reviewer(self):
        with self.assertRaises(ValueError):validate_review(self.pool,self.review('a',{'bad':self.base}))
        with self.assertRaises(ValueError):evaluate(self.pool,self.review('A',{}),self.review('a',{}))
    def test_packet_tamper(self):
        p=copy.deepcopy(self.pool);p['pairs'][0]['topic']='other'
        with self.assertRaises(ValueError):verify_pool(p)
    def test_only_eligible_stance_is_measured(self):
        pid=self.ids[0]
        u=dict(self.base,relation='insufficient_evidence',earlier_source_status='unavailable',same_actor='unclear')
        result=evaluate(self.pool,self.review('a',{pid:u}),self.review('b',{pid:self.base}))
        self.assertEqual(result['metrics']['relation']['paired'],1)
        self.assertEqual(result['metrics']['earlier_stance']['paired'],0)
        self.assertEqual(result['relation_given_both_comparable']['paired'],0)
    def test_site_packet(self):
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            self.assertEqual(json.loads((out/'data/pair_review_pool.json').read_text()),self.pool)
            self.assertTrue((out/'review.js').is_file())
            html=(out/'review.html').read_text()
            self.assertNotIn('__VERSION__',html)
            self.assertIn('Export saved reviews',html)
            self.assertIn('review.html',(out/'index.html').read_text())

if __name__=='__main__':unittest.main()
