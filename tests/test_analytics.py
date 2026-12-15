import unittest
from analytics import summarize
from classifier import train, evaluate, load_examples

class AnalyticsTests(unittest.TestCase):
    def test_empty(self):
        self.assertIsNone(summarize([])['adoption_to_force_days'])
    def test_event_dates(self):
        result=summarize([('2025-04-17','entry_into_force','x'),('2025-03-26','adoption','y')])
        self.assertEqual(result['adoption_to_force_days'],22)
        self.assertEqual(result['monthly'],{'2025-03':1,'2025-04':1})
    def test_classifier(self):
        examples=load_examples()
        self.assertFalse(set(x[0] for x in examples['train']) & set(x[0] for x in examples['test']))
        report=evaluate(train())
        self.assertEqual(report['macro avg']['support'],8)
        self.assertGreater(report['accuracy'],0)
