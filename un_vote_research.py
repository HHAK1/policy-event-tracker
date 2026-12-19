"""Noncommercial research using UN Dag Hammarskjold Library's v6 recorded voting data.

Each row contains observed UN votes, not inferred alliances. Full source CSV is
downloaded separately; a compact reproducible extract is committed for static hosting.
"""
from __future__ import annotations
import argparse, csv, gzip, hashlib, json, re
from collections import Counter
from pathlib import Path

SOURCE_RECORD="https://digitallibrary.un.org/record/4060887"
SOURCE_CSV=SOURCE_RECORD+"/files/2026_10_15_votes_ga.csv"
SOURCE_META=SOURCE_RECORD+"/files/2026_10_15_votes_ga_1.md"
EXPECTED_ROWS=954382
START="1992-03-02"
END="2026-09-17"
VOTES="YNAX"
# These are overlapping, reproducible metadata tags, not ML classifications.
TOPICS={
 "ukraine": ("Ukraine / Crimea",r"\bUKRAINE\b|\bCRIMEA\b|\bSEVASTOPOL\b"),
 "mideast": ("Palestine / Israel / Middle East",r"\bPALESTIN\w*|\bISRAEL\w*|\bMIDDLE EAST\b|\bGAZA\b|\bGOLAN\b|\bJERUSALEM\b"),
 "security": ("Disarmament / security",r"\bDISARMAMENT\b|\bNUCLEAR\b|\bARMS\b|\bARMAMENT\w*|\bWEAPONS\b|\bSECURITY\b|\bMILITARY\b"),
 "rights": ("Human rights / democracy",r"\bHUMAN RIGHTS\b|\bDEMOCRA\w*|\bTORTURE\b|\bDISCRIMINATION\b|\bRACISM\b|\bFREEDOM OF\b"),
 "development": ("Development / economy",r"\bDEVELOPMENT\b|\bECONOMIC\b|\bFINANC\w*|\bTRADE\b|\bDEBT\b|\bPOVERTY\b"),
 "decolonization": ("Decolonization / self-determination",r"\bDECOLONI[ZS]ATION\b|\bCOLONIAL\w*|\bSELF-DETERMINATION\b|\bNON-SELF-GOVERNING\b"),
}
FOCAL=["ARM","RUS","FRA","DEU","USA","GBR","GEO","AZE","TUR","IRN","CHN","IND","UKR","BLR","KAZ","GRC","ISR"]
def tag(title,agenda,subjects,symbol=""):
    hay=" ".join((title,agenda,subjects)).upper()
    return (["ukraine-es11"] if symbol.startswith("A/RES/ES-11/") else [])+[k for k,(_,pattern) in TOPICS.items() if re.search(pattern,hay)]
def clean_title(title):
    return re.sub(r"\s*:\s*(?:resolution|decision)\s*/\s*adopted by the General Assembly\s*$","",title,flags=re.I).strip()
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def compile_votes(path,strict=True):
    ballots={}; country_names={}; count=0
    with open(path,encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            count+=1
            date=r['date']
            if not START<=date<=END:continue
            k=r['undl_id']; c=r['ms_code']; v=r['ms_vote']
            if not k.isdigit() or not re.fullmatch(r'[A-Z]{3}',c) or v not in VOTES: raise ValueError(f'Bad vote row {k}/{c}/{v}')
            meta=(date,r['resolution'],clean_title(r['title']),r['agenda_title'],r['subjects'],tuple(int(float(r['total_'+n])) for n in ('yes','no','abstentions','non_voting')),int(float(r['total_ms'])))
            if k not in ballots: ballots[k]=(meta,{})
            old, votes=ballots[k]
            if old!=meta or c in votes: raise ValueError(f'Duplicate or inconsistent ballot {k}/{c}')
            votes[c]=v
            if c not in country_names or date>=country_names[c][0]:country_names[c]=(date,r['ms_name'])
    if strict and count!=EXPECTED_ROWS: raise ValueError(f'Expected {EXPECTED_ROWS} raw records, found {count}')
    codes=sorted(country_names); out=[]; vote_rows=0
    for k,(meta,vs) in sorted(ballots.items(),key=lambda x:(x[1][0][0],int(x[0]))):
        date,symbol,title,agenda,subjects,totals,total_ms=meta
        if 'ARM' not in vs: continue
        actual=Counter(vs.values())
        if tuple(actual[v] for v in VOTES)!=totals or len(vs)!=total_ms or sum(totals)!=total_ms:
            raise ValueError(f'Ballot totals mismatch {k}')
        vote_rows+=len(vs)
        out.append([date,symbol,k,title,tag(title,agenda,subjects,symbol),''.join(vs.get(c,'-') for c in codes),list(totals)])
    p={'schema':'apw-un-votes-v1','source':{'publisher':'United Nations Dag Hammarskjöld Library','record':SOURCE_RECORD,'file':SOURCE_CSV,'metadata':SOURCE_META,'version':'6 (15 October 2026)','terms':'Non-commercial use, with attribution','sha256':sha(path),'raw_rows':count},'start':START,'end':END,'country_codes':codes,'country_names':{c:country_names[c][1] for c in codes},'focal':FOCAL,'topics':{'ukraine-es11':{'label':'Ukraine emergency session (ES-11 resolutions)','pattern':'symbol begins A/RES/ES-11/'},**{k:{'label':l,'pattern':p} for k,(l,p) in TOPICS.items()}},'ballot_count':len(out),'vote_rows':vote_rows,'verified_totals':len(out),'ballots':out}
    verify(p)
    return p

def verify(p):
    if p['schema']!='apw-un-votes-v1' or p['source']['record']!=SOURCE_RECORD or p['source']['raw_rows']!=EXPECTED_ROWS:raise ValueError('Wrong source/schema')
    codes=p['country_codes'];assert codes==sorted(set(codes)) and 'ARM' in codes
    assert set(p['country_names'])==set(codes)
    assert set(p['focal'])<=set(codes)
    assert p['ballot_count']==len(p['ballots'])==p['verified_totals']>0
    arm=codes.index('ARM');seen=set();rows=0;last=('',0)
    for date,symbol,k,title,tags,vs,totals in p['ballots']:
        assert START<=date<=END and k.isdigit() and k not in seen and symbol.startswith('A/') and title
        assert (date,int(k))>=last
        last=(date,int(k));seen.add(k)
        assert len(vs)==len(codes) and set(vs)<=set(VOTES+'-') and vs[arm] in VOTES
        counts=Counter(vs)
        if [counts[v] for v in VOTES]!=totals:raise ValueError('Vote totals mismatch '+k)
        assert set(tags)<=set(p['topics'])
        rows+=sum(totals)
    assert rows==p['vote_rows']
    return True

def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return json.load(f)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('input');parser.add_argument('output',nargs='?')
    parser.add_argument('--verify',action='store_true'); a=parser.parse_args()
    if a.verify:
        p=read(a.input);verify(p)
        if a.output:assert compile_votes(a.output)==p
    else:
        p=compile_votes(a.input)
        Path(a.output).write_bytes(gzip.compress(json.dumps(p,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),mtime=0))
    print(p['ballot_count'],'verified ballots;',p['vote_rows'],'retained country-level observations;',len(p['country_codes']),'country codes;',p['source']['sha256'])
if __name__=='__main__':main()
