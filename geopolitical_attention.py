"""Lexical country visibility in Armenian PM/presidential archive headlines.

One language-neutral URL family per year. No stance, meeting, alliance or
causation inferred from a name match. Return all annual counts and up to four
deterministically selected original source records per country per year.
"""
from collections import defaultdict
from pathlib import Path
import argparse, json, re
from corpus_atlas import normalized, pattern, corpus_fingerprint, inventory
from corpus_audit import url_family

# Selected geopolitical neighbours, established partners and prominent goods
# trading economies. Fixed panel; not a data-dependent significance screen.
COUNTRIES=[
 ('RUS','Russia','Ռուսաստան',r'russia(?:n federation)?',r'ռուսաստան\w*'),
 ('CHN','China','Չինաստան',r'china|people\x27s republic of china',r'չինաստան\w*'),
 ('ARE','United Arab Emirates','Արաբական Միացյալ Էմիրություններ',r'united arab emirates|uae',r'արաբական\s+միացյալ\s+էմիրությ\w*|ապէ'),
 ('GEO','Georgia','Վրաստան',r'georgia',r'վրաստան\w*'),
 ('IRN','Iran','Իրան',r'iran',r'Իրան\w*'),
 ('USA','United States','ԱՄՆ',r'united states(?: of america)?|u\.s\.a\.|usa|u\.s\.',r'ամն(?:ի|ը|ում|ից)?|միացյալ\s+նահանգ\w*'),
 ('FRA','France','Ֆրանսիա',r'france',r'ֆրանսիա\w*'),
 ('DEU','Germany','Գերմանիա',r'germany',r'գերմանիա\w*'),
 ('GBR','United Kingdom','Մեծ Բրիտանիա',r'united kingdom|great britain|britain',r'մեծ\s+բրիտանիա\w*|միացյալ\s+թագավորությ\w*'),
 ('AZE','Azerbaijan','Ադրբեջան',r'azerbaijan',r'ադրբեջան\w*'),
 ('TUR','Türkiye','Թուրքիա',r'turkey|türkiye|turkiye',r'թուրքիա\w*'),
 ('BLR','Belarus','Բելառուս',r'belarus',r'բելառուս\w*'),
 ('KAZ','Kazakhstan','Ղազախստան',r'kazakhstan',r'ղազախստան\w*'),
 ('IND','India','Հնդկաստան',r'india',r'հնդկաստան\w*'),
 ('UKR','Ukraine','Ուկրաինա',r'ukraine',r'ուկրաինա\w*'),
 ('GRC','Greece','Հունաստան',r'greece',r'հունաստան\w*'),
 ('ISR','Israel','Իսրայել',r'israel',r'իսրայել\w*'),
 ('NLD','Netherlands','Նիդերլանդներ',r'netherlands|holland',r'նիդերլանդ\w*|հոլանդիա\w*'),
 ('ITA','Italy','Իտալիա',r'italy',r'իտալիա\w*'),
 ('CHE','Switzerland','Շվեյցարիա',r'switzerland',r'շվեյցարիա\w*'),
 ('BEL','Belgium','Բելգիա',r'belgium',r'բելգիա\w*'),
 ('BGR','Bulgaria','Բուլղարիա',r'bulgaria',r'բուլղարիա\w*'),
 ('VNM','Viet Nam','Վիետնամ',r'viet\s*nam',r'վիետնամ\w*'),
]
RULES=[(c,pattern(en),pattern(hy)) for c,_,__,en,hy in COUNTRIES if c!='IRN']
IRAN_HY=re.compile(r'(?<!\w)Իրան\w*(?!\w)') # Avoid lowercase Armenian pronoun իրան.
IRAN_EN=pattern('iran')
def hits(title,language):
    s=normalized(title[:400]);col=1 if language=='en' else 2
    matches={r[0] for r in RULES if r[col].search(s)}
    if (IRAN_EN.search(s) if language=='en' else IRAN_HY.search(title[:400])):matches.add('IRN')
    return matches

def compile_attention(rows):
    inventory(rows)
    groups=defaultdict(list)
    for r in rows:groups[url_family(r['source'])].append(r)
    years={str(y):{'families':0,'offices':{'pm':0,'president':0},'paired':0,'counts':{c:0 for c,*_ in COUNTRIES},'examples':{}} for y in range(2008,2027)}
    for _,editions in sorted(groups.items()):
        editions.sort(key=lambda r:r['language'])
        day=editions[0]['publication_date'];y=day[:4]
        if y not in years:continue
        row=years[y];row['families']+=1;row['offices'][editions[0]['office']]+=1;row['paired']+=len(editions)>1
        found={}
        for ed in editions:
            for c in hits(ed['headline'],ed['language']):found.setdefault(c,ed)
        for c,ed in found.items():
            row['counts'][c]+=1
            row['examples'].setdefault(c,[]).append({k:ed[k] for k in ('publication_date','headline','office','language','source')})
    for row in years.values():
        for c,examples in row['examples'].items():row['examples'][c]=sorted(examples,key=lambda r:(r['publication_date'],r['source']),reverse=True)[:4]
        assert all(0<=n<=row['families'] for n in row['counts'].values())
        assert sum(row['offices'].values())==row['families']
    return {'schema':'apw-geopolitical-attention-v1','archive_sha256':corpus_fingerprint(rows),'countries':[{'code':c,'en':en,'hy':hy} for c,en,hy,*_ in COUNTRIES],'years':years,'method':'Exact lexical names in available official headlines, any language edition; one count per URL family; not validated NER or tone.'}

def write_attention(rows,path):
    result=compile_attention(rows);Path(path).write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8');return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('output');p.add_argument('--verify',action='store_true');a=p.parse_args()
    rows=json.loads(Path(a.archive).read_text(encoding='utf-8'))
    if a.verify:
        assert compile_attention(rows)==json.loads(Path(a.output).read_text(encoding='utf-8'))
    else:write_attention(rows,a.output)
