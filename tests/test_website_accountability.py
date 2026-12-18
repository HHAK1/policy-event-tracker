import copy
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from accountability import archive_profiles, compile_cases, compile_profile, replay_case, history, retrieval
from evidence_register import compile_register
from build_site import build
from corpus_audit import url_family

ROOT=Path(__file__).resolve().parents[1]
load=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))

def row(lang,slug,text,day='2018-01-01',office='pm'):
    host='www.primeminister.am' if office=='pm' else 'www.president.am'
    return dict(source=f'https://{host}/{lang}/press-release/item/{day.replace("-","/")}/{slug}/',
                office=office,language=lang,section='press-release',publication_date=day,headline=text,text_origin='anchor')

class AccountabilityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=compile_register(load(ROOT/'data/evidence_register.json'))
        cls.extra=load(ROOT/'data/accountability_cases.json')
        cls.compiled=compile_cases(cls.base,cls.extra)
        cls.cases={x['id']:x for x in cls.compiled['cases']}
        cls.rows=[row('en','a','Nikol Pashinyan and Vladimir Putin'),row('hy','a','Նիկոլ Փաշինյան և Վլադիմիր Պուտին'),
                  row('en','b','Nikol Pashinyan'),row('hy','b','ՌԴ նախագահ Վլադիմիր Պուտին'),
                  row('en','c','Nikol Pashinyan and Russia'),row('hy','d','Առանց անունների')]
    def test_count_and_assessments(self):
        self.assertEqual(self.compiled['counts']['total'],22)
        self.assertEqual(self.compiled['counts']['new'],4)
        for k in ('snap-election-december-2018','anti-corruption-committee-2021','rome-statute-ratification'):
            self.assertEqual(self.cases[k]['assessment']['status'],'completion_documented')
        self.assertEqual(self.cases['protocol-13-parliament-vote']['assessment']['status'],'supported')
    def test_case_duplicate_rejected(self):
        x=copy.deepcopy(self.extra);x['cases'][0]['id']=self.base['cases'][0]['id']
        with self.assertRaises(ValueError):compile_cases(self.base,x)
    def test_no_evidence_before_publication(self):
        c=self.cases['snap-election-december-2018']
        self.assertIsNone(replay_case(c,'2018-10-15'))
        self.assertEqual(replay_case(c,'2018-12-09')['assessment']['status'],'progress_documented')
        self.assertEqual(replay_case(c,'2018-12-10')['assessment']['status'],'completion_documented')
    def test_no_backdating_retroactive_report(self):
        c=self.cases['anti-corruption-committee-2021']
        self.assertEqual(replay_case(c,'2021-10-23')['assessment']['status'],'insufficient_evidence')
        self.assertEqual(replay_case(c,'2022-10-24')['assessment']['status'],'completion_documented')
        self.assertEqual(c['assessment']['days_from_deadline'],-69)
    def test_replay_cutoff_and_exact_end(self):
        for c in self.cases.values():
            self.assertEqual(history(c)[-1]['assessment'],c['assessment'])
            self.assertEqual(replay_case(c,'2026-12-18')['as_of'],c['cutoff'])
    def test_bilingual_family_denominator(self):
        a=archive_profiles(self.rows)
        self.assertEqual((a['editions'],a['families'],a['paired']),(6,4,2))
        d={(r['year'],r['office'],r['language']):r for r in a['cells']}
        self.assertEqual(d[(2018,'pm','all')]['total'],4)
        self.assertEqual(d[(2018,'pm','en')]['total'],3)
        self.assertEqual(d[(2018,'pm','hy')]['total'],3)
    def test_co_mentions_same_edition_only(self):
        a=archive_profiles(self.rows)
        r=next(r for r in a['profiles']['pashinyan'] if r['language']=='all')
        self.assertEqual(r['matched'],3)
        self.assertEqual(r['neighbors']['putin'],1) # B is split across languages
        self.assertEqual(r['neighbors']['russia'],1)
        self.assertEqual(r['paired']=={'both':1,'en_only':1},True)
        self.assertEqual(len(r['discordant']),1)
    def test_no_fabricated_missing_matches(self):
        a=archive_profiles(self.rows)
        self.assertEqual(a['profiles']['khachaturyan'],[])
    def test_archive_reproducibility(self):
        self.assertEqual(archive_profiles(self.rows),archive_profiles(list(reversed(self.rows))))
    def test_duplicate_edition_rejected(self):
        with self.assertRaises(ValueError):archive_profiles(self.rows+[self.rows[0]])
    def test_retrieval_exact_family_and_abstention(self):
        try:import sklearn
        except ImportError:self.skipTest('Optional sklearn dependency')
        packet={'items':[dict(statement_id='a',family=url_family(self.rows[0]['source']),source=self.rows[0]['source'],publication_date='2018-01-01'),dict(statement_id='b',family=url_family(self.rows[2]['source']),source=self.rows[2]['source'],publication_date='2018-01-01')]}
        drafts={'drafts':{'a':{'paraphrase_en':'Vladimir Putin','paraphrase_hy':'Վլադիմիր Պուտին'},'b':{'paraphrase_en':'zzzzzzzz','paraphrase_hy':'զզզզզզզզ'}}}
        m=retrieval(self.rows,packet,drafts)['results']['en']['methods']['word']
        self.assertEqual(m['indexed'],2);self.assertEqual(m['hits']['1'],1)
        self.assertEqual(m['nonzero'],1);self.assertIsNone(m['details'][1]['rank'])
        self.assertLessEqual(m['details'][0]['narrowed_rank'],m['details'][0]['rank'])
    def test_profile_attribution_and_build(self):
        with TemporaryDirectory() as tmp:
            out=build(tmp);d=out/'data'
            self.assertTrue((out/'accountability.html').exists())
            self.assertIn('accountability.html',(out/'index.html').read_text())
            self.assertNotIn('__VERSION__',(out/'accountability.html').read_text())
            r=compile_profile(self.rows,load(d/'evidence_register.json'),self.extra,load(d/'armenian_review_packet.json'),load(d/'armenian_drafts.json'),load(d/'position_ledger.json'),load(d/'discourse.json'))
            self.assertEqual(r['counts']['profiles'],23)
            self.assertEqual(r['counts']['statements'],49)
            self.assertEqual(r['counts']['pairs'],13)
            self.assertEqual(r['counts']['independent_reviews'],0)
            p=r['profiles']['badasyan']
            self.assertIn('anti-corruption-committee-2021',p['case_ids'])
            self.assertNotIn('anti-corruption-committee-2021',r['profiles']['pashinyan']['case_ids'])
            for a in r['actors']:
                self.assertEqual(r['profiles'][a['id']]['statement_ids'],[x['statement_id'] for x in sorted([s for s in r['statements'] if s['speaker']==a['en']],key=lambda k:(k['publication_date'],k['statement_id']))])
if __name__=='__main__':unittest.main()
