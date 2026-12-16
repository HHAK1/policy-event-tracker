import unittest
from publication_model import load_labels,evaluate
class PublicationModelTests(unittest.TestCase):
    def test_pilot(self):
        rows=load_labels()
        self.assertEqual(len(rows),28)
        self.assertEqual(len({r['source'] for r in rows}),len(rows))
        self.assertEqual({r['label'] for r in rows},{'contact','statement','agreement'})
        report=evaluate(rows)
        self.assertEqual(report['samples'],28)
        for name in ('model','baseline'):
            self.assertEqual(sum(sum(row) for row in report[name]['confusion_matrix']),28)
