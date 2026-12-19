import json
from pathlib import Path
import unittest
from refresh_observatory import normalize,merge,refresh_wdi,fetch_wdi
from unittest.mock import patch
def row(slug='a',lang='en',origin='anchor',day='2026-12-19'):
    return dict(source=f'https://www.primeminister.am/{lang}/press-release/item/{day.replace("-","/")}/{slug}/',office='pm',language=lang,section='press-release',publication_date=day,headline='Nikol Pashinyan and Civil Contract',text_origin=origin)
class TestRefresh(unittest.TestCase):
    def test_append_and_keep_history(self):
        a,b,c=row(),row('b'),row('c')
        self.assertEqual({x['source'] for x in merge([a],[b],[a,b,c])},{b['source'],c['source']})
        self.assertEqual(merge([a],[b],[]),[b])
    def test_new_edition_retained(self):
        self.assertEqual(len(merge([row()],[row(lang='hy')],[])),1)
    def test_unknown_text_and_future_rejected(self):
        self.assertIsNone(normalize(row(origin='url_slug'),'2026-12-19'))
        self.assertIsNone(normalize(row(day='2026-12-20'),'2026-12-19'))
        self.assertEqual(normalize(row(),'2026-12-19')['tone'],None)
    def test_wdi_fallback_preserves_last_series(self):
        seed={'series':[{'id':'x','values':{'2016':1}}]}
        previous={'series':[{'id':'x','values':{'2016':2}}]}
        def fail(s,t):raise OSError()
        result,count=refresh_wdi(seed,previous,'2026-12-19',fail)
        self.assertEqual((result['series'][0]['values']['2016'],count),(2,0))
    def test_wdi_nulls_and_identity(self):
        s={'id':'ind'}
        data=[{},[{'indicator':{'id':'ind'},'countryiso3code':'ARM','date':'2016','value':2},{'indicator':{'id':'ind'},'countryiso3code':'ARM','date':'2017','value':None}]]
        with patch('refresh_observatory.read_url',return_value=json.dumps(data)):
            self.assertEqual(fetch_wdi(s,'2026-12-19')['values'],{'2016':2,'2017':None})
        data[1][0]['countryiso3code']='GEO'
        with patch('refresh_observatory.read_url',return_value=json.dumps(data)):
            with self.assertRaises(ValueError):fetch_wdi(s,'2026-12-19')
    def test_seed(self):
        x=json.loads(Path('data/national_indicators.json').read_text())
        self.assertEqual(len(x['series']),11)
        self.assertTrue(all(s['source'].startswith('https://data.worldbank.org/') for s in x['series']))
        self.assertEqual(x['series'][0]['values']['2020'],-7.2)
class TestMedia(unittest.TestCase):
    def test_exact_news_mentions_and_dedup(self):
        from media_refresh import parse,FEEDS,merge
        feed=FEEDS[1]
        xml='<rss><channel><item><title>Nikol Pashinyan and Civil Contract</title><link>https://www.azatutyun.am/a/123.html?utm_source=rss</link><pubDate>Sat, 19 Dec 2026 10:00:00 +0000</pubDate></item><item><title>unrelated host</title><link>https://example.com/a</link><pubDate>Sat, 19 Dec 2026 10:00:00 +0000</pubDate></item></channel></rss>'
        rows=parse(xml,feed,'2026-12-19')
        self.assertEqual(len(rows),1)
        self.assertIn('pashinyan',rows[0]['tags'])
        self.assertIn('civil',rows[0]['tags'])
        self.assertEqual(len(merge(rows,rows)),1)
        self.assertEqual(rows[0]['source'],'https://www.azatutyun.am/a/123.html')
    def test_no_article_date_no_record(self):
        from media_refresh import parse,FEEDS
        self.assertEqual(parse('<rss><channel><item><title>Headline</title><link>https://www.azatutyun.am/a/1.html</link></item></channel></rss>',FEEDS[1],'2026-12-19'),[])
