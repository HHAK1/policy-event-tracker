"""Public news RSS metadata and exact actor mentions; not an outlet sentiment model."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit,urlunsplit
import xml.etree.ElementTree as ET
import re
from html import unescape
from bulk_collect import robots_policy,read_url,AGENT
from discourse_corpus import entities
from corpus_atlas import normalized
from political_graph import RULES

FEEDS=(
    dict(id='azatutyun-hy',outlet='Azatutyun (RFE/RL)',lang='hy',url='https://www.azatutyun.am/api/zqtvml-vomx-tpeiok_',host='azatutyun.am',directory='https://www.azatutyun.am/rssfeeds'),
    dict(id='azatutyun-en',outlet='Azatutyun (RFE/RL)',lang='en',url='https://www.azatutyun.am/api/zkjprl-vomx-tpej_yq',host='azatutyun.am',directory='https://www.azatutyun.am/rssfeeds'),
    dict(id='newsam-hy',outlet='NEWS.am',lang='hy',url='https://news.am/hy/rss',host='news.am',directory='https://news.am/hy/rss'),
)
def href(s,host):
    try:u=urlsplit(s)
    except ValueError:return None
    if u.scheme!='https' or (u.hostname or '').removeprefix('www.')!=host:return None
    if not u.path or u.path=='/':return None
    return urlunsplit(('https',u.hostname,u.path.rstrip('/'),'',''))
def parsedate(s):
    try:
        try:d=parsedate_to_datetime(s)
        except (ValueError,TypeError):d=datetime.fromisoformat(s.replace('Z','+00:00'))
        if d.tzinfo is None:return None
        return d.astimezone(timezone.utc).isoformat()
    except (ValueError,TypeError,AttributeError,OverflowError):return None
def parse(body,feed,today):
    # RSS and Atom; public title/date/link only. Limit to bounded source items.
    tree=ET.fromstring(body)
    result=[]
    for item in list(tree.findall('.//item'))[:200]+list(tree.findall('.//{http://www.w3.org/2005/Atom}entry'))[:200]:
        def get(tag):
            n=item.find(tag)
            if n is None:n=item.find('{http://www.w3.org/2005/Atom}'+tag)
            return n
        title=get('title');link=get('link')
        if title is None or link is None:continue
        d=get('pubDate')
        if d is None:d=get('published')
        if d is None:continue
        url=href(link.attrib.get('href') or link.text or '',feed['host']);day=parsedate(d.text or '')
        title=' '.join(unescape(re.sub(r'<[^>]+>',' ',''.join(title.itertext()))).split())[:400]
        if not url or not day or day[:10]>today or not title:continue
        lang=feed['lang'];col=1 if lang=='en' else 2
        tags=sorted(set(entities(title,lang))|{p[0] for p in RULES if p[col].search(normalized(title))})
        result.append(dict(source=url,headline=title,published=day,day=day[:10],outlet=feed['outlet'],language=lang,feed=feed['id'],tags=tags))
    return result
def merge(prior,incoming):
    rows={}
    for r in [*prior,*incoming]:rows.setdefault(r['source'],r)
    return sorted(rows.values(),key=lambda x:(x['published'],x['source']),reverse=True)
def refresh(prior,today,offline=False):
    incoming=[];checks=[]
    if not offline:
        for f in FEEDS:
            status='ok';rows=[]
            try:
                policy=robots_policy('https://'+urlsplit(f['url']).netloc)
                if not policy.can_fetch(AGENT,f['url']):status='robots_disallowed'
                else:
                    rows=parse(read_url(f['url']),f,today)
                    if not rows:status='empty'
            except (OSError,ValueError,ET.ParseError):status='error'
            incoming.extend(rows);checks.append(dict(id=f['id'],status=status,records=len(rows)))
    records=merge(prior,incoming)
    return dict(schema='apw-news-coverage-v1',feeds=FEEDS,checks=checks,records=records,added=len(records)-len(merge(prior,[])),scope='News RSS headline entity mentions, not target-level sentiment or editorial endorsement.')
