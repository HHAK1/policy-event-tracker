import unittest
from bulk_collect import discover_bulk,coverage
class BulkTests(unittest.TestCase):
    def test_language_and_section(self):
        html='<a href="/hy/statements-and-messages/item/2016/04/04/speech/">Ելույթ</a><a href="/hy/statements-and-messages/item/2016/04/04/speech/?x=1">Duplicate</a><a href="/en/statements-and-messages/item/2016/04/04/speech/">English</a><a href="/hy/press-release/item/2016/04/04/news/">News</a>'
        rows=discover_bulk(html,'https://www.president.am/hy/statements-and-messages/page/10/')
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['headline'],'Ելույթ')
        self.assertEqual(rows[0]['language'],'hy')
        self.assertEqual(coverage(rows)['by_year'],{'2016':1})
