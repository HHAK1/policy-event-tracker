import copy
import json
from pathlib import Path
import unittest
from controlled_nlp import validate, verify_report, select, score

ROOT=Path(__file__).resolve().parents[1]
class ControlledTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((ROOT/'data/nlp_challenge.json').read_text())
        self.report=json.loads((ROOT/'data/nlp_results.json').read_text())
    def test_packet(self):
        self.assertEqual(len(validate(self.data)),12)
        self.assertEqual(len(self.data['rows']),192)
    def test_split(self):
        for task in ['speech_act','stance']:
            for training,n in [('bilingual',64),('english_only',32)]:
                a,b=select(self.data['rows'],task,training)
                self.assertEqual((len(a),len(b)),(n,32))
                self.assertFalse({x['group'] for x in a}&{x['group'] for x in b})
    def test_leakage(self):
        self.data['rows'][0]['split']='test'
        with self.assertRaises(ValueError):validate(self.data)
    def test_target(self):
        row=next(r for r in self.data['rows'] if r['task']=='stance')
        row['target']=None
        with self.assertRaises(ValueError):validate(self.data)
    def test_duplicate(self):
        self.data['rows'].append(copy.deepcopy(self.data['rows'][0]))
        with self.assertRaises(ValueError):validate(self.data)
    def test_report(self):
        self.assertEqual(verify_report(self.data,self.report),self.report)
    def test_stale_report(self):
        self.data['rows'][0]['text'] += ' modified'
        with self.assertRaises(ValueError):verify_report(self.data,self.report)
    def test_fake_metric(self):
        self.report['metrics'][0]['accuracy']=.99
        with self.assertRaises(ValueError):verify_report(self.data,self.report)
    def test_no_missing_predictions(self):
        self.report['predictions'].pop()
        with self.assertRaises(ValueError):verify_report(self.data,self.report)
    def test_score(self):
        m=score(['a','b','b','a'],['a','b','a','a'],['a','b'])
        self.assertEqual(m['accuracy'],.75)
        self.assertEqual(m['confusion'],[[2,0],[1,1]])
if __name__=='__main__':unittest.main()
