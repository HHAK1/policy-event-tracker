import unittest
from political_graph import election_register, compile_graph
from pathlib import Path
from html.parser import HTMLParser
class TestPoliticalGraph(unittest.TestCase):
    def test_elections(self):
        r=election_register()
        self.assertEqual([x['year'] for x in r['elections']],[2017,2018,2021,2026])
        self.assertEqual([x['seats'] for x in r['elections']],[105,132,107,105])
        self.assertTrue(all(abs(sum(g['seat_pct'] for g in x['groups'])-100)<.001 for x in r['elections']))
        self.assertEqual(r['elections'][-1]['groups'][0]['votes'],726819)
    def row(self,lang,title,slug='one'):
        return dict(source=f'https://www.primeminister.am/{lang}/press-release/item/2020/01/01/{slug}/',office='pm',language=lang,section='press-release',publication_date='2020-01-01',headline=title,text_origin='anchor',tone=None,period='revolution')
    def test_edition_pair(self):
        a=self.row('en','Nikol Pashinyan and Civil Contract')
        b=self.row('hy','Նիկոլ Փաշինյան և Քաղաքացիական պայմանագիր')
        r=compile_graph([a,b])
        self.assertEqual(r['counts']['families'],1)
        self.assertEqual(r['counts']['paired'],1)
        self.assertEqual(r['counts']['linked_pairs'],1)
    def test_no_cross_edition_inference(self):
        r=compile_graph([self.row('en','Nikol Pashinyan'),self.row('hy','Քաղաքացիական պայմանագիր')])
        self.assertEqual(r['counts']['matched_nodes'],2)
        self.assertEqual(r['counts']['linked_pairs'],0)
    def test_page_components_unique(self):
        class Parser(HTMLParser):
            ids=[]
            def handle_starttag(self,tag,attrs):
                a=dict(attrs)
                if 'id' in a:self.ids.append(a['id'])
        p=Parser();p.feed(Path('site/index.html').read_text())
        self.assertEqual(len(p.ids),len(set(p.ids)))
        for k in ('election-graph','discourse-graph','year-from','year-to','position-matrix','case-replay','ml-body'):
            self.assertIn(k,p.ids)
    def test_build_integrated(self):
        for file in ('.github/workflows/pages.yml','.github/workflows/website.yml'):
            s=Path(file).read_text()
            self.assertIn('political_graph.py dist/data/publications.json dist/data --verify',s)
            self.assertIn('node --check dist/political-map.js',s)
        self.assertIn('political-map.html',Path('build_site.py').read_text())

class UnifiedWebsiteTests(unittest.TestCase):
    def test_one_homepage_and_legacy_redirect(self):
        main=Path('site/index.html').read_text(encoding='utf-8')
        legacy=Path('site/political-map.html').read_text(encoding='utf-8')
        self.assertIn('id="discourse-graph"',main)
        self.assertIn('id="research"',main)
        self.assertIn('rel="canonical" href="https://hhak1.github.io/policy-event-tracker/"',main)
        self.assertIn('location.replace("./"+location.search+location.hash)',legacy)
        self.assertNotIn('id="discourse-graph"',legacy)
        self.assertNotIn('atlas-intro',main)
        self.assertIn('location.replace("archive.html"+location.search+h)',main)

    def test_focused_source_archive(self):
        source=Path('site/archive.html').read_text(encoding='utf-8')
        for field in ('publications','archive','comparison','figures','stream-status','search','pub-search'):
            self.assertIn('id="'+field+'"',source)
        self.assertNotIn('atlas-intro',source)
        self.assertNotIn('id="research-progress"',source)
        self.assertIn('href="index.html"',source)
        self.assertIn('archive.html',Path('build_site.py').read_text())
