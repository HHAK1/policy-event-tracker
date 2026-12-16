import unittest
from passage_retrieval import retrieve
from retrieval_benchmark import benchmark
from historical import load_history
class RetrievalTests(unittest.TestCase):
    def test_locator_only(self):
        rows=[dict(text='European Union partnership accession',source='a',locator=1),dict(text='agriculture harvest',source='b',locator=2)]
        result=retrieve(rows,'European Union')
        self.assertEqual(result[0]['source'],'a')
        self.assertNotIn('text',result[0])
    def test_empty(self):
        self.assertEqual(retrieve([],'text'),[])
    def test_proxy(self):
        result=benchmark(load_history())
        for row in result['results'].values():
            self.assertGreater(row['queries'],0)
            self.assertTrue(0<=row['mean_recall_at_5']<=1)
