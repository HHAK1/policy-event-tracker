import copy
import json
import tempfile
import unittest
from pathlib import Path
from evidence_register import compile_register
from build_site import build

ROOT = Path(__file__).resolve().parents[1]

class EvidenceRegisterTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads((ROOT/'data/evidence_register.json').read_text(encoding='utf-8'))

    def cases(self, raw=None):
        out = compile_register(self.raw if raw is None else raw)
        return {r['id']:r for r in out['cases']}

    def test_seed_register(self):
        rows = self.cases()
        self.assertEqual(len(rows),18)
        self.assertEqual(sum(r['assessment']['status']=='supported' for r in rows.values()),5)
        self.assertEqual(rows['vienna-investigation']['assessment']['status'],'progress_documented')
        self.assertEqual(rows['csto-participation']['assessment']['status'],'reported_departure')
        for r in rows.values():
            self.assertTrue(r['limit']['hy'])
            self.assertTrue(r['limit']['en'])

    def test_explicit_deadline(self):
        a = self.cases()
        self.assertEqual(a['prague-border-meeting']['assessment']['days_from_deadline'],3)
        self.assertEqual(a['prague-border-meeting']['assessment']['timing'],'after_deadline')
        self.assertEqual(a['prague-monitoring-launch']['assessment']['days_from_deadline'],-11)
        self.assertEqual(a['prague-monitoring-launch']['assessment']['timing'],'on_time')
        b = a['border-regulation-alignment']['assessment']
        self.assertEqual(b['timing'],'timing_unresolved')
        self.assertIsNone(b['days_from_deadline'])

    def test_self_corroboration_is_not_enough(self):
        a = next(c for c in self.raw['cases'] if c['id']=='cepa-negotiations')
        a['evidence'][0]['role']='same_party'
        self.assertEqual(self.cases()['cepa-negotiations']['assessment']['status'],'insufficient_evidence')

    def test_conflicting_documents_not_forced(self):
        a = next(c for c in self.raw['cases'] if c['id']=='cepa-negotiations')
        a['evidence'][1]['relation']='contradicts'
        self.assertEqual(self.cases()['cepa-negotiations']['assessment']['status'],'conflicting_evidence')

    def test_no_completion_not_broken_promise(self):
        a = next(c for c in self.raw['cases'] if c['id']=='prague-monitoring-launch')
        a['evidence'] = [a['evidence'][0]]
        b = self.cases()['prague-monitoring-launch']['assessment']
        self.assertEqual(b['status'],'progress_documented')
        self.assertEqual(b['timing'],'deadline_passed_unresolved')

    def test_future_evidence_rejected(self):
        a = self.raw['cases'][0]
        a['evidence'][0]['source']['document_date']='2026-01-01'
        with self.assertRaises(ValueError):
            compile_register(self.raw)

    def test_duplicate_sources_rejected(self):
        a = self.raw['cases'][0]
        a['evidence'].append(copy.deepcopy(a['evidence'][0]))
        with self.assertRaises(ValueError):
            compile_register(self.raw)

    def test_unknown_completion_date_not_imputed(self):
        a = next(c for c in self.raw['cases'] if c['id']=='prague-border-meeting')
        a['evidence'][0]['event_date']=None
        self.assertEqual(self.cases()['prague-border-meeting']['assessment']['timing'],'timing_unresolved')

    def test_prospective_completion_rejected(self):
        a = next(c for c in self.raw['cases'] if c['id']=='prague-border-meeting')
        a['evidence'][0]['event_date']='2022-11-04'
        with self.assertRaises(ValueError):
            compile_register(self.raw)

    def test_timing_only_on_commitment(self):
        a=next(c for c in self.raw['cases'] if c['id']=='cepa-negotiations')
        a['deadline']='2017-03-01'
        with self.assertRaises(ValueError):
            compile_register(self.raw)

    def test_site_export(self):
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            j=json.loads((out/'data/evidence_register.json').read_text())
            self.assertEqual(j,compile_register(self.raw))
            self.assertTrue((out/'evidence.js').is_file())
            self.assertNotIn('__VERSION__',(out/'evidence.html').read_text())
            self.assertIn('evidence.html',(out/'index.html').read_text())

if __name__=='__main__':
    unittest.main()
