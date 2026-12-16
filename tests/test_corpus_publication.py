import json,tempfile,unittest
from pathlib import Path
from prepare_corpus import prepare
class FakeAnalyzer:
    def polarity_scores(self,text): return {'compound':.5}
class CorpusTests(unittest.TestCase):
    def test_dedup_and_language_gate(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'in';root.mkdir()
            r=dict(source='https://www.president.am/en/press-release/item/2016/01/01/example/',office='president',language='en',section='press-release',publication_date='2016-01-01',headline='Example',text_origin='anchor')
            hy=dict(r,source=r['source'].replace('/en/','/hy/'),language='hy')
            (root/'publications.jsonl').write_text('\n'.join(json.dumps(x) for x in [r,r,hy]))
            s=prepare(root,Path(d)/'out',FakeAnalyzer())
            self.assertEqual(s['total'],2)
            self.assertEqual(s['scored'],1)
            self.assertEqual(s['tone']['positive'],1)
