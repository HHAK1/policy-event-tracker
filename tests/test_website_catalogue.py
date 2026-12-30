"""Check the evidence catalogue and navigation contracts without a network."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'

class Markup(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = []
        self.hrefs = []
        self.feed(path.read_text(encoding='utf-8'))
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a' and 'href' in attrs:
            self.hrefs.append(attrs['href'])

class WebsiteCatalogueTest(unittest.TestCase):
    def test_metadata_and_routes(self):
        html = (SITE / 'catalogue.html').read_text(encoding='utf-8')
        data = json.loads(re.search(r'<script type="application/json" id="catalog-data">(.*?)</script>', html, re.S).group(1))
        markup = Markup(SITE / 'catalogue.html')
        self.assertGreaterEqual(len(data), 20)
        self.assertEqual(len(markup.ids), len(set(markup.ids)))
        self.assertEqual(len({r[0] for r in data}), len(data))
        for row in data:
            self.assertEqual(len(row), 10)
            key, title, area, kind, coverage, source, limit, route, raw, external = row
            self.assertTrue(all(row[:8]))
            self.assertIn(key, markup.ids)
            href = urlsplit(route)
            self.assertTrue((SITE / href.path).is_file(), route)
            if href.fragment:
                self.assertIn(href.fragment, Markup(SITE / href.path).ids, route)
            if raw != '#':
                self.assertTrue(raw.startswith('data/') or (SITE / raw).is_file())
            if external:
                self.assertEqual(urlsplit(external).scheme, 'https')
    def test_navigation_routes(self):
        js = (SITE / 'workspace.js').read_text(encoding='utf-8')
        routes = re.findall(r"'([a-z0-9-]+\.html(?:#[a-z0-9-]+)?)'", js)
        self.assertGreaterEqual(len(set(routes)), 30)
        for route in set(routes):
            href = urlsplit(route)
            self.assertTrue((SITE / href.path).is_file(), route)
            if href.fragment:
                self.assertIn(href.fragment, Markup(SITE / href.path).ids, route)
        build = (ROOT / 'build_site.py').read_text(encoding='utf-8')
        for asset in ('workspace.js','workspace.css','catalogue.html','catalogue.css','catalogue.js'):
            self.assertIn("'"+asset+"'", build)

if __name__ == '__main__':
    unittest.main()

