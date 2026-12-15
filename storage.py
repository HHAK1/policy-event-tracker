"""Store each event once, even when messages are replayed."""
import sqlite3

def save_events(rows, db='policy_events.db'):
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE IF NOT EXISTS events (event_id TEXT PRIMARY KEY, event_date TEXT NOT NULL, category TEXT NOT NULL, title TEXT NOT NULL, source TEXT NOT NULL)')
        con.executemany('INSERT OR IGNORE INTO events VALUES (?, ?, ?, ?, ?)', ((r['event_id'], r['event_date'], r['category'], r['title'], r['source']) for r in rows))

def timeline(db='policy_events.db'):
    save_events([], db)
    with sqlite3.connect(db) as con:
        return con.execute('SELECT event_date, category, title FROM events ORDER BY event_date, event_id').fetchall()

if __name__ == '__main__':
    for row in timeline():
        print(' | '.join(row))
