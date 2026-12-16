import unittest
from speech_pilot import select,extract
class SpeechTests(unittest.TestCase):
    def test_select(self):
        r=dict(source='https://example.org/a',language='hy',office='pm',period='recent',section='statements-and-messages')
        self.assertEqual(select([r,dict(r,source='https://example.org/b',section='press-release')]),[r])
    def test_extract(self):
        text='This is an example of a long paragraph for a synthetic extraction test. '*6
        selector,parts=extract('<nav><p>Navigation</p></nav><article><p>'+text+'</p></article>')
        self.assertEqual(selector,'article')
        self.assertEqual(len(parts),1)
        self.assertNotIn('Navigation',parts[0])
    def test_no_whole_page_fallback(self):
        self.assertEqual(extract('<body><p>'+('Unrelated text '*40)+'</p></body>'),(None,[]))
