import copy,csv,json,tempfile,unittest
from pathlib import Path
from build_site import build
from evidence_register import compile_register
from observatory import view_at,compile_histories,compile_retrieval,compile_turnout
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
class ObservatoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.out=build(cls.tmp.name)
        cls.raw=read(ROOT/'data/evidence_register.json')
        cls.reg=compile_register(cls.raw)
        cls.cases={r['id']:r for r in cls.reg['cases']}
        cls.obs=read(cls.out/'data/observatory.json')
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_new_documentary_cases(self):
        for cid,status in [('sargsyan-premiership-2014-2018','reported_departure'),('early-election-june-2021','completion_documented'),('constitutional-referendum-april-2020','reported_departure'),('minimum-wage-68000','completion_documented'),('minimum-wage-75000','completion_documented')]:
            self.assertEqual(self.cases[cid]['assessment']['status'],status)
        self.assertEqual(len(self.cases),18)
    def test_conditional_sargsyan_no_future_leak(self):
        c=self.cases['sargsyan-premiership-2014-2018']
        self.assertIsNone(view_at(c,'2014-04-09'))
        self.assertEqual(view_at(c,'2017-12-31')['assessment']['status'],'insufficient_evidence')
        self.assertEqual(view_at(c,'2018-04-17')['assessment']['status'],'reported_departure')
    def test_statute_publication_vs_effective(self):
        c=self.cases['minimum-wage-75000']
        a=view_at(c,'2022-12-22')
        self.assertEqual(a['assessment']['status'],'progress_documented')
        self.assertEqual(a['pending_legal_indices'],[1])
        self.assertEqual(view_at(c,'2023-01-01')['assessment']['status'],'completion_documented')
        self.assertEqual(view_at(c,'2023-01-01')['assessment']['days_from_deadline'],0)
    def test_legal_prospective_requires_authority(self):
        d=copy.deepcopy(self.raw);c=next(c for c in d['cases'] if c['id']=='minimum-wage-75000');c['evidence'][1]['role']='same_party'
        with self.assertRaises(ValueError):compile_register(d)
    def test_legal_requires_date(self):
        d=copy.deepcopy(self.raw);c=next(c for c in d['cases'] if c['id']=='minimum-wage-68000');c['evidence'][1]['event_date']=None
        with self.assertRaises(ValueError):compile_register(d)
    def test_anchor_and_source_dates(self):
        c=self.cases['prague-monitoring-launch']
        # Actual launch in October; confirming source published in December.
        self.assertNotEqual(view_at(c,'2022-11-01')['assessment']['status'],'completion_documented')
        self.assertEqual(view_at(c,'2022-12-19')['assessment']['status'],'completion_documented')
    def test_no_extension_past_observation(self):
        c=self.cases['eaeu-council-hosting-2020'];r=view_at(c,'2026-12-18')
        self.assertEqual(r['as_of'],c['cutoff']);self.assertEqual(r['assessment'],c['assessment'])
    def test_terminal_snapshots_reproduce_register(self):
        for h in compile_histories(self.reg):
            self.assertEqual(h['points'][-1]['assessment'],self.cases[h['case_id']]['assessment'])
    def test_visible_source_dates(self):
        for h in self.obs['histories']:
            c=self.cases[h['case_id']]
            for p in h['points']:
                for i in p['visible_indices']:
                    e=c['evidence'][i];self.assertLessEqual(e['source']['document_date'],p['as_of'])
                    if i not in p['pending_legal_indices'] and e['event_date']:self.assertLessEqual(e['event_date'],p['as_of'])
    def test_retrieval_complete_actual_sources(self):
        r=self.obs['retrieval'];self.assertEqual(len(r['documents']),36);self.assertEqual(len(r['queries']),36)
        docs={d['id']:d for d in r['documents']}
        known={e['source']['url'] for c in self.reg['cases'] for e in c['evidence']}
        self.assertEqual({d['url'] for d in docs.values()},known)
        for q in r['queries']:
            self.assertEqual(q['query'],self.cases[q['case_id']]['statement']['en'])
            for m in q['methods'].values():
                ids=[p['id'] for p in m['ranking']]
                self.assertEqual(len(ids),len(set(ids)));self.assertEqual(len(ids),q['eligible'])
                self.assertTrue(all(docs[i]['document_date']<=q['cutoff'] for i in ids))
                self.assertTrue(set(q['relevant'])<=set(ids))
                self.assertEqual([i+1 for i,k in enumerate(ids) if k in q['relevant']],m['ranks'])
    def test_dual_cutoff_metrics(self):
        r={(m['regime'],m['method']):m for m in self.obs['retrieval']['metrics']}
        self.assertAlmostEqual(r['case_cutoff','recency']['recall5'],.8611111111111112)
        self.assertAlmostEqual(r['common_cutoff','recency']['recall5'],.1388888888888889)
        self.assertGreater(r['common_cutoff','bm25']['rr'],r['common_cutoff','recency']['rr'])
        self.assertEqual(compile_retrieval(self.reg),self.obs['retrieval'])
    def test_cec_totals(self):
        t=self.obs['turnout'];self.assertEqual(t['total'],{'electors':2595512,'participants':1281997})
        self.assertAlmostEqual(t['national_turnout'],1281997/2595512)
        self.assertEqual(len(t['rows']),12);self.assertIsNone(t['publication_date'])
    def test_cec_reject_invalid(self):
        t=read(ROOT/'data/election_turnout_2021.json');t['rows'][0]['participants']+=1
        with self.assertRaises(ValueError):compile_turnout(t)
        t=read(ROOT/'data/election_turnout_2021.json');t['rows'][0]['electors']=0
        with self.assertRaises(ValueError):compile_turnout(t)
    def test_wages(self):
        rows=self.obs['wages'];self.assertEqual([(r['previous'],r['new']) for r in rows],[(55000,68000),(68000,75000)])
        self.assertEqual([r['effective'] for r in rows],['2020-01-01','2023-01-01'])
    def test_replay_measured_on_build(self):
        r=self.obs['fiscal_replay'];self.assertEqual((r['raw_messages'],r['unique_observations']),(40,36))
        self.assertEqual([x['observations'] for x in r['cutoffs']],[0,12,24,36])
    def test_site_provenance(self):
        self.assertEqual(self.obs['register_sha256'],self.reg['input_sha256'])
        self.assertEqual(self.obs['coverage']['cases'],18);self.assertEqual(self.obs['coverage']['source_links'],53)
        self.assertEqual(self.obs['coverage']['independent_reviews'],0)
        self.assertIn('observatory.html',(self.out/'index.html').read_text())
        self.assertNotIn('__VERSION__',(self.out/'observatory.html').read_text())
if __name__=='__main__':unittest.main()
