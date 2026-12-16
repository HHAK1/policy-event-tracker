import sqlite3
import tempfile
import unittest
from pathlib import Path
from storage import save_events,research_rows,save_windows,timeline
from research import load_research

class MetadataTests(unittest.TestCase):
    def test_legacy_migration_and_replay(self):
        e=load_research()[0]
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'legacy.db')
            with sqlite3.connect(db) as con:
                con.execute('CREATE TABLE events (event_id TEXT PRIMARY KEY,event_date TEXT,category TEXT,title TEXT,source TEXT)')
                con.execute('INSERT INTO events VALUES (?,?,?,?,?)',tuple(e[k] for k in ('event_id','event_date','category','title','source')))
            save_events([e,e],db)
            self.assertEqual(len(timeline(db)),1)
            self.assertEqual(research_rows(db)[0]['case_id'],e['case_id'])
            self.assertEqual(research_rows(db)[0]['publisher'],e['publisher'])
    def test_window_replacement(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'window.db')
            row={'window_start':'2025-01-01','window_end':'2025-01-31','case_id':'a','unique_events':2}
            save_windows([row],db)
            save_windows([dict(row,unique_events=3)],db)
            with sqlite3.connect(db) as con:
                self.assertEqual(con.execute('SELECT unique_events FROM event_windows').fetchall(),[(3,)])
