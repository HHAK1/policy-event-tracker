"""Persistent event IDs and evidence metadata; old five-column DBs migrate in place."""
import sqlite3

REQUIRED = ('event_id','event_date','category','title','source')
METADATA = ('case_id','stage','source_publication_date','publisher','evidence_type','date_basis')
FIELDS = REQUIRED + METADATA

def ensure_schema(con):
    con.execute('CREATE TABLE IF NOT EXISTS events (event_id TEXT PRIMARY KEY, event_date TEXT NOT NULL, category TEXT NOT NULL, title TEXT NOT NULL, source TEXT NOT NULL)')
    existing = {r[1] for r in con.execute('PRAGMA table_info(events)')}
    for field in METADATA:
        if field not in existing:
            con.execute('ALTER TABLE events ADD COLUMN ' + field + ' TEXT')

def save_events(rows, db='policy_events.db'):
    with sqlite3.connect(db, timeout=30) as con:
        ensure_schema(con)
        columns = ','.join(FIELDS)
        placeholders = ','.join('?' for _ in FIELDS)
        updates = ','.join(f'{f}=COALESCE(events.{f}, excluded.{f})' for f in METADATA)
        con.executemany(f'INSERT INTO events ({columns}) VALUES ({placeholders}) ON CONFLICT(event_id) DO UPDATE SET {updates}',
                        (tuple(r[f] for f in REQUIRED) + tuple(r.get(f) for f in METADATA) for r in rows))

def timeline(db='policy_events.db'):
    save_events([], db)
    with sqlite3.connect(db) as con:
        return con.execute('SELECT event_date, category, title FROM events ORDER BY event_date, event_id').fetchall()

def research_rows(db='policy_events.db'):
    save_events([], db)
    with sqlite3.connect(db) as con:
        con.row_factory = sqlite3.Row
        return [dict(r) for r in con.execute('SELECT * FROM events ORDER BY event_date,event_id')]

def save_windows(rows, db='policy_windows.db'):
    """Atomically replace a complete-mode Spark snapshot."""
    with sqlite3.connect(db, timeout=30) as con:
        con.execute('CREATE TABLE IF NOT EXISTS event_windows (window_start TEXT, window_end TEXT, case_id TEXT, unique_events INTEGER, PRIMARY KEY(window_start,case_id))')
        con.execute('DELETE FROM event_windows')
        con.executemany('INSERT INTO event_windows VALUES (?,?,?,?)', ((r['window_start'],r['window_end'],r['case_id'],r['unique_events']) for r in rows))

if __name__ == '__main__':
    for row in timeline():
        print(' | '.join(row))
