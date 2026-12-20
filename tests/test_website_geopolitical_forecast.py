import unittest, math
from collections import Counter
from geopolitical_forecast import read_gzip, verify, OUTPUT, HEADLINES
from geopolitical_latent import read, verify as verify_latent
class MechanismResearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p=read_gzip(OUTPUT)
    def test_lineage(self):
        self.assertTrue(verify(self.p));self.assertTrue(verify_latent(read()))
    def test_chronological_predictions_metrics(self):
        b=self.p['ballot'];r=b['ballots'];self.assertEqual(len(r),519)
        self.assertEqual(Counter(x['actual'] for x in r),{0:391,1:8,2:120})
        for name,m in b['test']['models'].items():
            loss=-sum(math.log(max(1e-12,x['probabilities'][name][x['actual']])) for x in r)/len(r)
            self.assertAlmostEqual(loss,m['overall']['log_loss'],places=4)
        self.assertEqual(sum(x['novel'] for x in r),157)
        self.assertEqual(len(read_gzip(HEADLINES)['rows']),4241)
    def test_null_and_negative_results(self):
        m=self.p['ballot']['test'];self.assertLess(m['boost_graph_null']['real'],min(m['boost_graph_null']['losses']))
        self.assertLess(m['models']['boosted_full']['overall']['log_loss'],m['models']['boosted_text']['overall']['log_loss'])
        e=self.p['edge']['models'];self.assertLess(e['own_ridge']['overall']['rmse'],e['graph_ridge']['overall']['rmse'])
        for v in self.p['panel']['specifications'].values():
            self.assertEqual(v['main']['n'],352)
