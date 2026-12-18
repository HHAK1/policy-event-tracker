"""Build the V21 temporal graph from exact source families and documented elections."""
import argparse, json, itertools
from collections import defaultdict, Counter
from pathlib import Path
from corpus_atlas import inventory, corpus_fingerprint, normalized, pattern
from corpus_audit import url_family
from discourse_corpus import ALL_ENTITIES, entities, load, save

# Match explicit names only; electoral relationships use a separate register.
PARTIES=[
 ('rpa','Republican Party','Հանրապետական կուսակցություն',r'republican party of armenia|armenian republican party',r'հայաստանի հանրապետական կուսակց\w*'),
 ('prosperous','Prosperous Armenia','Բարգավաճ Հայաստան',r'prosperous armenia',r'բարգավաճ հայաստան\w*'),
 ('tsarukyan-bloc','Tsarukyan Alliance','Ծառուկյան դաշինք',r'tsarukyan (?:alliance|bloc|faction)',r'ծառուկյան[»”"\s]+(?:դաշինք|խմբակց)\w*'),
 ('yelk','Yelk','Ելք',r'yelk',r'ելք[»”"\s]+(?:դաշինք|խմբակց)\w*'),
 ('arf','Armenian Revolutionary Federation','Հայ Յեղափոխական Դաշնակցություն',r'armenian revolutionary federation|dashnaktsutyun',r'հայ յեղափոխական դաշնակց\w*'),
 ('my-step','My Step','Իմ քայլը',r'my step[”"\s]+(?:alliance|bloc|faction)',r'իմ քայլը[»”"\s]+(?:դաշինք|խմբակց)\w*'),
 ('bright','Bright Armenia','Լուսավոր Հայաստան',r'bright armenia',r'լուսավոր հայաստան\w*'),
 ('civil','Civil Contract','Քաղաքացիական պայմանագիր',r'civil contract',r'քաղաքացիական պայմանագիր\w*'),
 ('armenia-alliance','Armenia Alliance','Հայաստան դաշինք',r'armenia (?:alliance|bloc)',r'հայաստան[»”"\s]+(?:դաշինք|խմբակց)\w*'),
 ('honor','With Honor','Պատիվ ունեմ',r'(?:with honor|with honour|i have the honour|i have honor)[”"\s]+(?:alliance|bloc|faction)',r'պատիվ ունեմ[»”"\s]+(?:դաշինք|խմբակց)\w*'),
 ('strong','Strong Armenia Alliance','Ուժեղ Հայաստան',r'strong armenia (?:alliance|party|bloc)',r'ուժեղ հայաստան[»”"\s]+(?:դաշինք|կուսակց)\w*'),
]
RULES=[(p[0],pattern(p[3]),pattern(p[4])) for p in PARTIES]

def election_register():
    reg=load(Path(__file__).parent/'data/election_results.json')
    expected={2017:105,2018:132,2021:107,2026:105}
    ids={p[0] for p in PARTIES}
    for e in reg['elections']:
        assert e['seats']==expected[e['year']]==sum(x['seats'] for x in e['groups'])
        assert len({x['id'] for x in e['groups']})==len(e['groups'])
        assert all(x['id'] in ids and x['votes']>0 and 0<x['vote_pct']<=100 and x['seats']>=0 for x in e['groups'])
        assert all(x['from'] in reg['people'] or x['from'] in ids for x in e['links'])
        assert all(x['to'] in {g['id'] for g in e['groups']} and x['source'].startswith('https://') for x in e['links'])
        for g in e['groups']:
            g['seat_pct']=round(100*g['seats']/e['seats'],4)
            g['seat_vote_gap_pp']=round(g['seat_pct']-g['vote_pct'],4)
    return reg

def compile_graph(rows):
    inventory(rows)
    groups=defaultdict(list)
    for r in rows:
        t=normalized(r['headline'][:400]);col=1 if r['language']=='en' else 2
        tags=sorted(set(entities(r['headline'][:400],r['language']))|{p[0] for p in RULES if p[col].search(t)})
        groups[url_family(r['source'])].append(dict(source=r['source'],language=r['language'],tags=tags))
    indexed={url_family(r['source']):(r['publication_date'],r['office']) for r in rows}
    families=[dict(id=f,date=indexed[f][0],office=indexed[f][1],editions=sorted(ed,key=lambda r:r['language'])) for f,ed in sorted(groups.items())]
    nodes=[dict(id=x[0],en=x[1],hy=x[2],kind=x[3]) for x in ALL_ENTITIES]+[dict(id=x[0],en=x[1],hy=x[2],kind='party') for x in PARTIES]
    counts=Counter(x for f in families for x in set(t for ed in f['editions'] for t in ed['tags']))
    pairs=Counter()
    for f in families:
        pairs.update(set(p for e in f['editions'] for p in itertools.combinations(e['tags'],2)))
    return dict(schema='apw-political-map-v1',archive_sha256=corpus_fingerprint(rows),counts=dict(editions=len(rows),families=len(families),paired=sum(len(x['editions'])==2 for x in families),node_rules=len(nodes),matched_nodes=len(counts),linked_pairs=len(pairs),matched_families=sum(any(e['tags'] for e in f['editions']) for f in families)),nodes=nodes,families=families,elections=election_register())

def main():
    p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('output_dir');p.add_argument('--verify',action='store_true'); a=p.parse_args()
    result=compile_graph(load(a.archive));target=Path(a.output_dir)/'political-map.json'
    if a.verify:
        if result!=load(target):raise ValueError('Graph replay mismatch')
    else:save(target,result)
    print(result['counts'])
if __name__=='__main__':main()
