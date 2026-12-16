"""Discover official Council publication URLs; candidates are not confirmed events."""
import argparse
import hashlib
import json
import re
import sqlite3
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

POLICY_PAGE = 'https://www.consilium.europa.eu/en/policies/armenia/'
ARCHIVE = 'https://www.consilium.europa.eu/en/press/press-releases/?DateFrom=&DateTo=&keyword=Armenia&page='
PM_ROOT = 'https://www.primeminister.am/en/'
PM_SECTIONS = ('press-release','interviews-and-press-conferences','statements-and-messages')
PM_PATTERN = re.compile(r'^/en/(?:press-release|interviews-and-press-conferences|statements-and-messages)/item/(\d{4})/(\d{2})/(\d{2})/([^/]+)/?(r'^/en/press/press-releases/(\d{4})/(\d{2})/(\d{2})/([^/]+)/?$')

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.href = None
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.href = dict(attrs).get('href')
            self.parts = []
    def handle_data(self, data):
        if self.href:
            self.parts.append(data)
    def handle_endtag(self, tag):
        if tag == 'a':
            if self.href:
                self.links.append((self.href, ' '.join(' '.join(self.parts).split())))
            self.href = None

def discover(html, page):
    parser = Links()
    parser.feed(html)
    records = {}
    for href, label in parser.links:
        url = urlsplit(urljoin(page, href))
        if url.scheme != 'https':
            continue
        if url.hostname == 'www.consilium.europa.eu':
            match = PATTERN.fullmatch(url.path)
            publisher = 'EU Council'
        elif url.hostname == 'www.primeminister.am':
            match = PM_PATTERN.fullmatch(url.path)
            publisher = 'Armenian PM office'
        else:
            continue
        if not match:
            continue
        y, m, d, slug = match.groups()
        if publisher == 'EU Council' and 'armeni' not in (slug + ' ' + label).lower():
            continue
        try:
            published = date(int(y), int(m), int(d)).isoformat()
        except ValueError:
            continue
        canonical = 'https://' + url.hostname + url.path.rstrip('/') + '/'
        candidate_id = hashlib.sha256(canonical.encode()).hexdigest()
        if candidate_id in records and (not label or len(records[candidate_id]['headline']) <= len(label)):
            continue
        records[candidate_id] = {'candidate_id':candidate_id, 'source':canonical, 'publisher':publisher,
           'headline':label or slug.replace('-', ' '), 'publication_date':published,
           'publication_date_basis':'URL path, pending review',
           'review_status':'unreviewed', 'discovered_at':datetime.now(timezone.utc).isoformat()}
    return list(records.values())

def store_candidates(records, db='candidates.db'):
    new = 0
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE IF NOT EXISTS candidates (candidate_id TEXT PRIMARY KEY, payload TEXT NOT NULL)')
        for record in records:
            cur = con.execute('INSERT OR IGNORE INTO candidates VALUES (?, ?)', (record['candidate_id'],json.dumps(record,ensure_ascii=False)))
            new += cur.rowcount
    return new

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pages', type=int, default=1, choices=range(0,51))
    parser.add_argument('--source', choices=('council','pm','both'), default='both')
    parser.add_argument('--db', default='candidates.db')
    args = parser.parse_args()
    pages = []
    if args.source in ('council','both'):
        pages.extend([POLICY_PAGE] + [ARCHIVE+str(i) for i in range(1,args.pages+1)])
    if args.source in ('pm','both'):
        for section in PM_SECTIONS:
            pages.append(PM_ROOT+section+'/')
            pages.extend(PM_ROOT+section+'/page/'+str(i)+'/' for i in range(2,args.pages+1))
    found = {}
    import time
    for page in pages:
        time.sleep(1)
        try:
            req = Request(page, headers={'User-Agent':'PSL-PolicyEventTracker/1.0 (academic prototype)'})
            with urlopen(req, timeout=20) as response:
                html = response.read(4_000_000).decode('utf-8',errors='replace')
            records = discover(html,page)
            if not records:
                print('No matching links; check page layout or access:',page)
            for record in records:
                found[record['candidate_id']] = record
        except (OSError, ValueError) as exc:
            print('Source unavailable:',page,exc)
    if not found:
        raise SystemExit('No candidate links collected; no successful ingestion claimed.')
    print('Discovered:',len(found),'New:',store_candidates(found.values(),args.db))
    with sqlite3.connect(args.db) as con:
        with open('candidates.jsonl','w',encoding='utf-8') as out:
            for (payload,) in con.execute('SELECT payload FROM candidates ORDER BY candidate_id'):
                out.write(payload+'\n')

if __name__ == '__main__':
    main()
)
PATTERN = re.compile(r'^/en/press/press-releases/(\d{4})/(\d{2})/(\d{2})/([^/]+)/?$')

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.href = None
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.href = dict(attrs).get('href')
            self.parts = []
    def handle_data(self, data):
        if self.href:
            self.parts.append(data)
    def handle_endtag(self, tag):
        if tag == 'a':
            if self.href:
                self.links.append((self.href, ' '.join(' '.join(self.parts).split())))
            self.href = None

def discover(html, page):
    parser = Links()
    parser.feed(html)
    records = {}
    for href, label in parser.links:
        url = urlsplit(urljoin(page, href))
        if url.scheme != 'https' or url.hostname != 'www.consilium.europa.eu':
            continue
        match = PATTERN.fullmatch(url.path)
        if not match:
            continue
        y, m, d, slug = match.groups()
        if 'armeni' not in (slug + ' ' + label).lower():
            continue
        try:
            published = date(int(y), int(m), int(d)).isoformat()
        except ValueError:
            continue
        canonical = 'https://www.consilium.europa.eu' + url.path.rstrip('/') + '/'
        candidate_id = hashlib.sha256(canonical.encode()).hexdigest()
        records[candidate_id] = {'candidate_id':candidate_id, 'source':canonical,
           'headline':label or slug.replace('-', ' '), 'publication_date':published,
           'publication_date_basis':'URL path, pending review',
           'review_status':'unreviewed', 'discovered_at':datetime.now(timezone.utc).isoformat()}
    return list(records.values())

def store_candidates(records, db='candidates.db'):
    new = 0
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE IF NOT EXISTS candidates (candidate_id TEXT PRIMARY KEY, payload TEXT NOT NULL)')
        for record in records:
            cur = con.execute('INSERT OR IGNORE INTO candidates VALUES (?, ?)', (record['candidate_id'],json.dumps(record,ensure_ascii=False)))
            new += cur.rowcount
    return new

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pages', type=int, default=1, choices=range(0,6))
    parser.add_argument('--db', default='candidates.db')
    args = parser.parse_args()
    pages = [POLICY_PAGE] + [ARCHIVE+str(i) for i in range(1,args.pages+1)]
    found = {}
    for page in pages:
        try:
            req = Request(page, headers={'User-Agent':'PSL-PolicyEventTracker/1.0 (academic prototype)'})
            with urlopen(req, timeout=20) as response:
                html = response.read(4_000_000).decode('utf-8',errors='replace')
            records = discover(html,page)
            if not records:
                print('No matching links; check page layout or access:',page)
            for record in records:
                found[record['candidate_id']] = record
        except (OSError, ValueError) as exc:
            print('Source unavailable:',page,exc)
    if not found:
        raise SystemExit('No candidate links collected; no successful ingestion claimed.')
    print('Discovered:',len(found),'New:',store_candidates(found.values(),args.db))
    with sqlite3.connect(args.db) as con:
        with open('candidates.jsonl','w',encoding='utf-8') as out:
            for (payload,) in con.execute('SELECT payload FROM candidates ORDER BY candidate_id'):
                out.write(payload+'\n')

if __name__ == '__main__':
    main()
