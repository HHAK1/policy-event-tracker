import copy
import json
from pathlib import Path
import tempfile
import unittest
from pair_review import digest
from speech_inventory import summarize, verify, select, metadata
from speech_snapshot import compile_snapshot
from build_site import build

ROOT=Path(__file__).resolve().parents[1]
def read(name): return json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.packet=read('speech_inventory_packet.json')
        self.prior=read('pair_review_pool.json')

    def test_selected_sources_frozen_and_disjoint(self):
        verify(self.packet)
        self.assertEqual(len(self.packet['rows']),240)
        self.assertEqual(len({x['family'] for x in self.packet['rows']}),240)
        self.assertTrue(all(x['family'] not in self.packet['prior_families'] for x in self.packet['rows']))

    def test_modified_packet_rejected(self):
        p=copy.deepcopy(self.packet)
        p['rows'][0]['language']='hy' if p['rows'][0]['language']=='en' else 'en'
        with self.assertRaises(ValueError): verify(p)

    def test_duplicated_url_family_rejected_even_with_new_digest(self):
        p=copy.deepcopy(self.packet)
        p['rows'][1]=p['rows'][0]
        p['packet_id']=digest({k:v for k,v in p.items() if k!='packet_id'})
        with self.assertRaises(ValueError): verify(p)

    def test_selection_reproducible_in_input_order(self):
        archive=list(self.packet['rows'])
        prior=read('speech_prior_sources.json')
        self.assertEqual(select(archive,self.prior,prior,8),select(list(reversed(archive)),self.prior,prior,8))

    def test_metadata_rejects_mismatched_official_source(self):
        row=copy.deepcopy(self.packet['rows'][0])
        row['publication_date']='2000-01-01'
        with self.assertRaises(ValueError): metadata(row)

    def test_summary_exact_hash_dedup_and_missing_report(self):
        reports=[]
        for office in ('pm','president'):
            results=[dict(source=r['source'],status='no_article_container') for r in self.packet['rows'] if r['office']==office]
            results[0].update(status='extracted',text_sha256='a'*64,paragraph_count=4,selector='.news-text',retrieved_at='2026-12-18T12:00:00+00:00')
            reports.append(dict(packet_id=self.packet['packet_id'],office=office,results=results))
        s=summarize(self.packet,reports,self.prior)
        self.assertEqual(s['extracted'],2)
        self.assertEqual(s['distinct_candidates'],1)
        self.assertEqual(s['exact_hash_exclusions'],1)
        with self.assertRaises(ValueError): summarize(self.packet,reports[:1],self.prior)

    def test_partial_snapshot_does_not_count_pending_as_failed(self):
        pm=read('speech_extraction_pm.json')
        report=compile_snapshot(self.packet,[pm],self.prior,{'packet_id':self.packet['packet_id'],'run_id':1})
        self.assertEqual(report['processed'],120)
        self.assertEqual(report['pending'],120)
        self.assertEqual(report['selected'],240)
        self.assertFalse(report['complete'])
        self.assertEqual(sum(report['status_counts'].values()),120)

    def test_website_publishes_inventory_and_blank_review(self):
        import csv
        with tempfile.TemporaryDirectory() as d:
            out=build(d)
            packet=json.loads((out/'data'/'speech_inventory_packet.json').read_text())
            report=json.loads((out/'data'/'speech_inventory.json').read_text())
            self.assertEqual(packet['packet_id'],report['packet_id'])
            self.assertEqual(report['distinct_candidates'],len(report['rows']))
            self.assertTrue(report['complete'])
            self.assertEqual(report['pending'],0)
            self.assertEqual(report['distinct_candidates'],216)
            self.assertEqual(report['paragraphs'],3380)
            self.assertEqual(len({r['text_sha256'] for r in report['rows']}),216)
            with (out/'data'/'speech_annotation_template.csv').open(encoding='utf-8-sig',newline='') as f:
                reviews=list(csv.DictReader(f))
            with (out/'data'/'speech_annotation_reserve.csv').open(encoding='utf-8-sig',newline='') as f:
                reserve=list(csv.DictReader(f))
            self.assertEqual(len(reviews)+len(reserve),report['distinct_candidates'])
            self.assertTrue(all(r['sample_partition']=='development' and r['publication_date']<'2024-01-01' for r in reviews))
            self.assertTrue(all(r['sample_partition']=='reserve' and r['publication_date']>='2024-01-01' for r in reserve))
            self.assertTrue(all(not r['speaker'] and not r['stance'] and not r['speech_act'] for r in reviews+reserve))
            self.assertNotIn('__VERSION__',(out/'speech.html').read_text())
            self.assertIn('speech.html',(out/'index.html').read_text())

if __name__=='__main__': unittest.main()
