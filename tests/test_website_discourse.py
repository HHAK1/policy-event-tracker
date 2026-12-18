import copy,csv,json,tempfile,unittest
from pathlib import Path
from build_site import build
from discourse_corpus import entities, sentence_states, analyze, load, verify_packet, review_rows, digest
from discourse_validation import compile_frozen
from genre_benchmark import partitions, mask_genre
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
class DiscourseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet=load(DATA/'discourse_packet.json')
        cls.report=compile_frozen(DATA)
    def test_packet_scope_and_disjoint(self):
        self.assertTrue(verify_packet(self.packet))
        self.assertEqual(len(self.packet['rows']),96)
        self.assertTrue(all(r['publication_date']<'2024-01-01' for r in self.packet['rows']))
        self.assertEqual(len({r['family'] for r in self.packet['rows']}),96)
        self.assertFalse(set(self.packet['excluded_families'])&{r['family'] for r in self.packet['rows']})
    def test_packet_rejects_modification(self):
        p=copy.deepcopy(self.packet);p['rows'][0]['publication_date']='2026-01-01'
        with self.assertRaises(ValueError):verify_packet(p)
    def test_extraction_actual_counts(self):
        r=self.report
        self.assertEqual(r['selected'],96)
        self.assertEqual(r['statuses'],{'extracted':81,'no_article_container':11,'error':1,'host_blocked':3})
        self.assertEqual(r['summary']['documents'],81)
        self.assertEqual(r['summary']['paragraphs'],1300)
        self.assertEqual(r['summary']['contexts'],805)
        self.assertEqual(r['summary']['states'],{'no_cue':727,'positive_cue':25,'critical_cue':15,'ambiguous':37,'mixed_cues':1})
        self.assertEqual(r['summary']['body_only'],158)
        self.assertEqual(r['summary']['anchor_overlap'],35)
    def test_hash_disjoint(self):
        hs={d['text_sha256'] for d in self.report['documents']}
        self.assertEqual(len(hs),81)
        self.assertFalse(hs&set(self.packet['excluded_hashes']))
    def test_no_raw_body_published(self):
        for d in self.report['documents']:
            self.assertFalse(set(d)&{'text','paragraphs','sentences','body','html','headline','quote'})
            for c in d['contexts']:
                self.assertEqual(set(c),{'entity','state','cue_ids','paragraph','sentence'})
                self.assertLessEqual(c['paragraph'],d['paragraph_count'])
    def test_context_count_reconciles(self):
        s=self.report['summary']
        self.assertEqual(sum(s['states'].values()),s['contexts'])
        self.assertEqual(s['anchor_overlap']+s['body_only'],s['body_entities'])
        self.assertEqual(s['anchor_overlap']+s['anchor_only'],s['anchor_entities'])
    def test_president_403_stops_fetches(self):
        p=load(DATA/'discourse_president.json')['results']
        i=next(i for i,row in enumerate(p) if row.get('http_status')==403)
        self.assertTrue(all(r['status']=='host_blocked' for r in p[i+1:]))
    def test_review_sheet_hidden_labels(self):
        rows=review_rows(self.report)
        self.assertEqual(len(rows),96)
        self.assertEqual(len({r['review_id'] for r in rows}),96)
        self.assertTrue(all('state' not in r and 'cue_ids' not in r for r in rows))
        self.assertEqual({r['language'] for r in rows},{'en','hy'})
    def test_hy_acronym_and_country_gate(self):
        self.assertNotIn('eu',entities('Ես պատրաստ եմ','hy'))
        self.assertIn('eu',entities('ԵՄ-ի հետ համագործակցություն','hy'))
        self.assertNotIn('iran',entities('իրանը','hy'))
        self.assertIn('iran',entities('Իրանի հետ հանդիպում','hy'))
    def test_competing_target_abstention(self):
        r=sentence_states('Russia and France welcome cooperation.','en')
        self.assertEqual({x['state'] for x in r},{'ambiguous'})
    def test_negation_abstention(self):
        r=sentence_states('We do not support Russia.','en')
        self.assertEqual(r[0]['state'],'ambiguous')
    def test_positive_and_no_cue(self):
        self.assertEqual(sentence_states('We welcome cooperation with France.','en')[0]['state'],'positive_cue')
        self.assertEqual(sentence_states('France was mentioned.','en')[0]['state'],'no_cue')
    def test_locator_ordinals(self):
        result=analyze(['France was mentioned. We welcome cooperation with France.','We express concern about Russia.'],'en')
        self.assertEqual(result['sentence_count'],3)
        self.assertEqual([(x['paragraph'],x['sentence']) for x in result['contexts']],[(1,1),(1,2),(2,1)])
    def test_website_export(self):
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            for x in ('discourse.html','discourse.js','discourse.css','data/discourse.json','data/discourse-review.csv'):
                self.assertTrue((out/x).is_file())
            html=(out/'discourse.html').read_text(encoding='utf-8')
            self.assertNotIn('__VERSION__',html)
            self.assertIn('not speaker sentiment',html)
            self.assertIn('href="discourse.html"',(out/'index.html').read_text(encoding='utf-8'))
    def test_genre_shift_and_duplicate_guard(self):
        def row(day,slug,text):
            return {'source':'https://www.primeminister.am/en/statements-and-messages/item/'+day.replace('-','/')+'/'+slug+'/','language':'en','section':'statements-and-messages','publication_date':day,'headline':text}
        rows=[row('2019-01-01','a','Repeated headline'),row('2020-01-01','b','REPEATED HEADLINE'),row('2022-01-01','c','Different anchor'),row('2024-01-01','d','Future reserve')]
        p,ex,n=partitions(rows,'en')
        self.assertEqual((len(p['train']),len(p['validation']),len(p['test'])),(1,0,1))
        self.assertEqual(ex,{'validation':1})
        self.assertEqual(n,3)
    def test_genre_mask(self):
        self.assertNotIn('interview',mask_genre('interview with leader','en'))
        self.assertNotIn('հարցազրույց',mask_genre('հարցազրույցը','hy'))
