import copy,json,tempfile,unittest
from pathlib import Path
from build_site import build
from corpus_atlas import inventory,aggregate,tags,ENTITY_PATTERNS,TOPIC_PATTERNS,compile_atlas,corpus_fingerprint

def record(slug, lang, text, year='2021', office='pm',section='press-release'):
    # Small engineering fixtures only; not evidence or ML examples.
    host='www.primeminister.am' if office=='pm' else 'www.president.am'
    return dict(source=f'https://{host}/{lang}/{section}/item/{year}/01/01/{slug}/', language=lang,
                office=office,section=section,publication_date=year+'-01-01',headline=text,text_origin='anchor')

class AtlasTests(unittest.TestCase):
    def setUp(self):
        self.rows=[record('sample-a','en','Nikol Pashinyan and Vladimir Putin'),
                   record('sample-a','hy','Նիկոլ Փաշինյանը և Վլադիմիր Պուտինը'),
                   record('sample-b','en','Emmanuel Macron and Nikol Pashinyan'),
                   record('sample-c','hy','ԵՄ և ԵԱՏՄ','2022'),
                   record('sample-d','en','World Bank','2023')]
    def test_family_dedup(self):
        families=inventory(self.rows)
        self.assertEqual(len(families),4)
        self.assertEqual(sum(len(f['editions']) for f in families),5)
        self.assertEqual(sum(len(f['editions'])==2 for f in families),1)
    def test_counts_and_lift(self):
        result=aggregate(inventory(self.rows))
        self.assertEqual(result['families'],4)
        self.assertEqual(result['entities']['pashinyan'],2)
        edge=next(e for e in result['edges'] if {e['a'],e['b']}=={'pashinyan','putin'})
        self.assertEqual(edge['count'],1)
        self.assertEqual(edge['lift'],2)
    def test_language_gate(self):
        f=inventory(self.rows)
        self.assertEqual(aggregate(f,'en')['families'],3)
        self.assertEqual(aggregate(f,'hy')['families'],2)
        self.assertEqual(aggregate(f,'hy')['entities']['pashinyan'],1)
    def test_year_gate(self):
        f=inventory(self.rows)
        self.assertEqual(aggregate(f,start='2022-01-01',end='2022-12-31')['families'],1)
        self.assertNotIn('pashinyan',aggregate(f,start='2022-01-01')['entities'])
    def test_office_and_section_gate(self):
        f=inventory(self.rows)
        self.assertEqual(aggregate(f,office='president')['families'],0)
        self.assertEqual(aggregate(f,section='statements-and-messages')['families'],0)
    def test_eu_false_positive(self):
        self.assertNotIn('eu',tags('Ես պատրաստ եմ','hy',ENTITY_PATTERNS))
        self.assertIn('eu',tags('ԵՄ-ի հետ համագործակցություն','hy',ENTITY_PATTERNS))
        self.assertIn('eu',tags('European Union','en',ENTITY_PATTERNS))
    def test_un_false_positive(self):
        self.assertNotIn('un',tags('un texte','en',ENTITY_PATTERNS))
        self.assertIn('un',tags('UN headquarters','en',ENTITY_PATTERNS))
    def test_surname_disambiguation(self):
        self.assertNotIn('sargsyan',tags('Արմեն Սարգսյանը','hy',ENTITY_PATTERNS))
        self.assertIn('sarkissian',tags('Արմեն Սարգսյանը','hy',ENTITY_PATTERNS))
        self.assertIn('sargsyan',tags('Սերժ Սարգսյանը','hy',ENTITY_PATTERNS))
    def test_topic_matching(self):
        self.assertIn('karabakh',tags('Լեռնային Ղարաբաղի հարց','hy',TOPIC_PATTERNS))
        self.assertIn('peace',tags('Peace treaty negotiations','en',TOPIC_PATTERNS))
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):inventory(self.rows+self.rows[:1])
    def test_source_domain_gate(self):
        bad=dict(self.rows[0],source=self.rows[0]['source'].replace('www.primeminister.am','example.com'))
        with self.assertRaises(ValueError):inventory([bad])
    def test_family_metadata_conflict(self):
        rows=copy.deepcopy(self.rows);rows[1]['publication_date']='2020-01-01'
        with self.assertRaises(ValueError):inventory(rows)
    def test_fingerprint_order_invariant_tone_excluded(self):
        a=corpus_fingerprint(self.rows); b=[dict(r,tone=0.8) for r in reversed(self.rows)]
        self.assertEqual(a,corpus_fingerprint(b))
        b[0]['headline']+=' modified'
        self.assertNotEqual(a,corpus_fingerprint(b))
    def test_graph_deterministic(self):
        self.assertEqual(compile_atlas(self.rows,False),compile_atlas(list(reversed(self.rows)),False))
    def test_page_export(self):
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            for x in ('atlas.html','atlas.js','atlas.css'):
                self.assertTrue((out/x).is_file())
            html=(out/'atlas.html').read_text(encoding='utf-8')
            self.assertNotIn('__VERSION__',html)
            self.assertIn('not an alliance',html)
            self.assertIn('href="atlas.html"',(out/'index.html').read_text(encoding='utf-8'))
    def test_model_counts_not_manually_published(self):
        # Actual corpus should only be published after the artifact preparation and model run.
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            self.assertFalse((out/'data'/'corpus-atlas.json').exists())
