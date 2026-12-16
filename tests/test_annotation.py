import unittest
from annotation_sample import sample
from annotation_agreement import compare
class AnnotationTests(unittest.TestCase):
    def test_sample(self):
        r=dict(language='hy',text_origin='anchor',headline='Հայաստանի մասին',source='https://example.org/a',publication_date='2020-01-01',office='pm',section='press-release',period='prewar')
        rows=sample([r,dict(r,source='https://example.org/b'),dict(r,language='en')])
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['tone'],'')
    def test_agreement(self):
        a={'a':dict(headline='a',source='x',tone='positive'),'b':dict(headline='b',source='y',tone='neutral')}
        b={'a':dict(a['a']),'b':dict(a['b'],tone='negative')}
        self.assertEqual(compare(a,b)['agreement'],.5)
