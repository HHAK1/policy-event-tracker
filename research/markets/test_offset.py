import unittest, csv
from offset import compare,peaks,leader
from backtest import run
from pathlib import Path

def read(name):
    with (Path(__file__).parent/'resilience'/f'{name}.csv').open() as f:return list(csv.DictReader(f))

class Checks(unittest.TestCase):
    def test_net(self):
        r=compare({'A':50,'B':20},{'A':30,'C':30},'A')
        self.assertEqual((r['other_gains'],r['other_declines'],r['offset'],r['new_recorded']),(30,-20,.5,30))
        self.assertIsNone(compare({'A':5},{'A':5},'A')['offset'])
    def test_disappearance(self):
        self.assertEqual(compare({'A':2,'B':1},{'B':3},'A')['full'],1)
        self.assertEqual(leader({'B':4,'A':4}),'A')
    def test_peaks(self):
        a=peaks([{'B':8},{'C':9},{'A':10,'B':1}],'A')
        self.assertEqual((a['joint_cover'],a['separate_cover']),(.8,1))
    def test_history(self):
        d={('x',y,'country','USD'):{'A':10,'B':y} for y in range(1,4)}
        self.assertFalse(run(d))
        d['x',4,'country','USD']={'A':5,'B':100}
        a=run(d)[0]
        self.assertEqual((a['joint'],a['separate'],a['actual']),(0,0,1))
    def test_results(self):
        rows=[r for r in read('offsets') if r['unit']=='country']
        a=[r for r in rows if float(r['loss'])>0]
        self.assertEqual((len(rows),len(a),sum(float(r['other_net'])>0 for r in a),sum(int(r['full']) for r in a)),(43,22,14,5))
        for r in rows:
            self.assertAlmostEqual(float(r['other_net'])-float(r['loss']),float(r['total_change']),places=4)
        b=[r for r in a if int(r['observed_years'])>=3]
        self.assertEqual([len(b)]+[sum(int(r['first_cover_years'] or 99)<=h for r in b) for h in (1,2,3)],[14,3,6,6])
        m=[r for r in a if r['kg_full']]
        self.assertEqual((len(m),sum(int(r['kg_full']) for r in m)),(17,2))
        t=[r for r in read('backtest') if r['unit']=='country']
        self.assertEqual(len(t),16)
        for key,n,success in [('joint',4,1),('separate',10,3)]:
            p=[r for r in t if float(r[key])>=float(r['loss'])]
            self.assertEqual((len(p),sum(int(r['actual']) for r in p)),(n,success))
