import unittest
from collect import discover,PM_ROOT
class PMCollectorTests(unittest.TestCase):
    def test_pm_links(self):
        path='/en/press-release/item/2026/12/02/Nikol-Pashinyan-Vladimir-Putin'
        html=f'<a href="{path}">Meeting</a><a href="{path}/?x=1">A much longer description</a><a href="/en/press-release/page/2/">Next</a>'
        records=discover(html,PM_ROOT+'press-release/')
        self.assertEqual(len(records),1)
        self.assertEqual(records[0]['headline'],'Meeting')
        self.assertEqual(records[0]['publisher'],'Armenian PM office')
        self.assertEqual(records[0]['publication_date'],'2026-12-02')
        self.assertNotIn('event_date',records[0])
