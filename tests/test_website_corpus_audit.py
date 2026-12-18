import copy
import json
from pathlib import Path
import tempfile
import unittest
from corpus_audit import audit, url_family
from pair_review import digest
from build_site import build
ROOT=Path(__file__).resolve().parents[1]

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.pool=json.loads((ROOT/'data/pair_review_pool.json').read_text())
        self.report=audit(self.pool)

    def test_frozen_packet_counts(self):
        self.assertEqual(self.report['pair_count'],60)
        self.assertEqual(self.report['source_urls'],20)
        self.assertEqual(self.report['source_families'],18)
        self.assertEqual(self.report['multi_url_families'],2)
        self.assertEqual(self.report['component_pair_counts'],[60])
        self.assertFalse(self.report['retain_all_disjoint_split_possible'])

    def test_grouping_keeps_institutions_separate(self):
        self.assertEqual(url_family('https://www.primeminister.am/hy/a/b/'),url_family('https://www.primeminister.am/en/a/b/'))
        self.assertNotEqual(url_family('https://www.primeminister.am/hy/a/b/'),url_family('https://www.president.am/en/a/b/'))

    def test_split_covers_every_pair_once(self):
        ids={p['pair_id'] for p in self.pool['pairs']}
        for row in self.report['temporal_splits']:
            train,test,excluded=map(set,(row['train_pair_ids'],row['test_pair_ids'],row['excluded_pair_ids']))
            self.assertEqual(train|test|excluded,ids)
            self.assertFalse(train&test or train&excluded or test&excluded)
            self.assertEqual(row['shared_families'],0)
            for pair in self.pool['pairs']:
                if pair['pair_id'] in train:
                    self.assertLess(pair['later']['publication_date'],row['cutoff'])
                elif pair['pair_id'] in test:
                    self.assertGreaterEqual(pair['earlier']['publication_date'],row['cutoff'])

    def test_known_temporal_counts(self):
        expected=[(5,27,28),(5,27,28),(27,2,31),(48,0,12),(55,0,5)]
        self.assertEqual([(r['train_pairs'],r['test_pairs'],r['excluded_pairs']) for r in self.report['temporal_splits']],expected)

    def test_modified_packet_fails(self):
        pool=copy.deepcopy(self.pool)
        pool['pairs'][0]['topic']='other'
        with self.assertRaises(ValueError): audit(pool)

    def test_distinct_components_can_be_split(self):
        pool=copy.deepcopy(self.pool)
        first=pool['pairs'][0]
        used={url_family(first[side]['source']) for side in ('earlier','later')}
        other=next(p for p in pool['pairs'][1:] if all(url_family(p[s]['source']) not in used for s in ('earlier','later')))
        small={k:v for k,v in pool.items() if k!='packet_id'}
        small['pairs']=[first,other]
        report=audit(dict(small,packet_id=digest(small)))
        self.assertEqual(report['component_pair_counts'],[1,1])
        self.assertTrue(report['retain_all_disjoint_split_possible'])

    def test_website_publishes_recomputed_report(self):
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            self.assertEqual(json.loads((out/'data/corpus_audit.json').read_text()),self.report)
            self.assertIn('audit.html',(out/'index.html').read_text())
            self.assertNotIn('__VERSION__',(out/'audit.html').read_text())
            self.assertTrue((out/'audit.js').is_file())

if __name__=='__main__': unittest.main()
