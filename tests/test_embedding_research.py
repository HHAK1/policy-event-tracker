import unittest
import numpy as np
from embedding_research import rank_passages,pair_candidates
class EmbeddingTests(unittest.TestCase):
    def test_limit_per_document(self):
        rows=[dict(language='hy',document_id='a',source='a',locator=i) for i in range(3)]+[dict(language='hy',document_id='b',source='b',locator=1)]
        self.assertEqual(rank_passages(rows,[.9,.8,.7,.6],'hy'),[0,1,3])
    def test_temporal_and_language_guard(self):
        def row(id,date,language='hy'):
            return dict(document_id=id,source=id,publication_date=date,language=language,locator=1,text_sha256='hash',office='pm',text='not exported')
        rows=[row('a','2020-03-01'),row('b','2020-01-01'),row('c','2020-03-05'),row('d','2020-01-01','en')]
        pairs=pair_candidates(rows,[0,1,2,3],np.array([[1.,0.],[1.,0.],[1.,0.],[1.,0.]]),'topic')
        self.assertEqual(len(pairs),2)
        self.assertTrue(all(r['earlier_publication_date']<r['later_publication_date'] for r in pairs))
        self.assertTrue(all(r['days_apart']>=30 and r['relation']=='' for r in pairs))
        self.assertNotIn('text',pairs[0])
