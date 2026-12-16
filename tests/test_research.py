import unittest
from datetime import date
from research import load_research, case_summary
from urllib.parse import urlsplit
from collect import discover, store_candidates, POLICY_PAGE
from tempfile import TemporaryDirectory
from pathlib import Path

class ResearchTests(unittest.TestCase):
    def test_curated_data(self):
        events = load_research()
        self.assertEqual(len(events),44)
        self.assertEqual(len({e['event_id'] for e in events}),44)
        for e in events:
            date.fromisoformat(e['event_date'])
            date.fromisoformat(e['source_publication_date'])
            self.assertEqual(urlsplit(e['source']).scheme,'https')
            self.assertTrue(e['case_id'])
        s = case_summary(events)
        self.assertEqual(s['accession_law']['count'],6)
        self.assertEqual(s['accession_law']['adoption_to_force_days'],22)
        self.assertEqual(sum(v['count'] for v in s.values()),44)

    def test_candidate_parser_and_dedup(self):
        html = '''<a href="/en/press/press-releases/2025/01/30/armenia-test/">Armenia <b>test</b></a>
        <a href="/en/press/press-releases/2025/01/30/armenia-test/?ref=abc">Duplicate</a>
        <a href="/en/press/press-releases/2025/01/30/other/">Other</a>
        <a href="https://example.com/en/press/press-releases/2025/01/30/armenia-test/">External</a>'''
        records=discover(html,POLICY_PAGE)
        self.assertEqual(len(records),1)
        self.assertEqual(records[0]['review_status'],'unreviewed')
        self.assertNotIn('event_date',records[0])
        with TemporaryDirectory() as d:
            db=str(Path(d)/'candidates.db')
            self.assertEqual(store_candidates(records,db),1)
            self.assertEqual(store_candidates(records,db),0)
