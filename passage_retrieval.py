"""Retrieve candidate passages in original source documents. Export locators, not full text."""
import argparse,csv,hashlib,json,re,time
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
from urllib.error import HTTPError
from bulk_collect import HOSTS,AGENT,robots_policy,read_url
from speech_pilot import extract

# Parallel research queries are a fixed exploratory protocol, not stance labels.
QUERIES={
 'karabakh_security':{'en':'Nagorno Karabakh security rights self determination ceasefire negotiations','hy':'Լեռնային Ղարաբաղ Արցախ անվտանգություն իրավունքներ ինքնորոշում հրադադար բանակցություններ'},
 'eu_integration':{'en':'European Union membership accession partnership integration cooperation','hy':'Եվրոպական միություն անդամակցություն գործընկերություն ինտեգրում համագործակցություն'},
 'csto':{'en':'Collective Security Treaty Organization CSTO membership security obligations participation','hy':'Հավաքական անվտանգության պայմանագրի կազմակերպություն ՀԱՊԿ անդամակցություն անվտանգության պարտավորություններ մասնակցություն'},
 'border_peace':{'en':'border delimitation territorial integrity peace treaty normalization','hy':'սահմանազատում տարածքային ամբողջականություն խաղաղության պայմանագիր հարաբերությունների կարգավորում'},
 'economic_policy':{'en':'economic development investment employment public finance reforms','hy':'տնտեսական զարգացում ներդրումներ զբաղվածություն պետական ֆինանսներ բարեփոխումներ'}
}

def retrieve(passages,query,k=10):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    if not passages:return []
    text=[r['text'] for r in passages]
    model=TfidfVectorizer(analyzer='char',ngram_range=(3,5),sublinear_tf=True,max_features=60000)
    try: matrix=model.fit_transform(text)
    except ValueError:return []
    scores=cosine_similarity(model.transform([query]),matrix).ravel()
    order=sorted(range(len(passages)),key=lambda i:(-scores[i],passages[i]['source'],passages[i]['locator']))
    return [dict(**{key:v for key,v in passages[i].items() if key!='text'},similarity=round(float(scores[i]),6)) for i in order[:k] if scores[i]>0]

def acquire(rows):
    policies={};blocked=set();passages=[];audit=[]
    for r in rows:
        source=r['source'];u=urlsplit(source)
        if u.scheme!='https' or u.hostname not in HOSTS.values():
            audit.append({'source':source,'status':'unsupported_source'});continue
        host=u.hostname
        if host in blocked:
            audit.append({'source':source,'status':'host_blocked'});continue
        try:
            if host not in policies:policies[host]=robots_policy('https://'+host)
            policy=policies[host]
            if not policy.can_fetch(AGENT,source):
                audit.append({'source':source,'status':'robots_disallowed'});continue
            time.sleep(max(2,policy.crawl_delay(AGENT) or 0,policy.crawl_delay('*') or 0))
            selector,parts=extract(read_url(source))
            digest=hashlib.sha256('\n'.join(parts).encode()).hexdigest()
            if not parts or digest!=r['text_sha256']:
                audit.append({'source':source,'status':'text_changed_or_missing'});continue
            for i,text in enumerate(parts,1):
                passages.append({'source':source,'document_id':r['document_id'],'language':r['language'],'period':r['period'],'publication_date':r['publication_date'],'office':r['office'],'selector':selector,'locator':i,'text_sha256':digest,'text':text})
            audit.append({'source':source,'status':'indexed','passages':len(parts)})
        except (OSError,ValueError) as e:
            audit.append({'source':source,'status':'error','error':str(e)})
            if isinstance(e,HTTPError) and e.code in (403,429):blocked.add(host)
    return passages,audit

def run(input_csv,out,limit=60):
    with open(input_csv,encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    # Deterministic round-robin across language and historical strata.
    from collections import defaultdict
    groups=defaultdict(list)
    for r in sorted(rows,key=lambda x:x['source']):groups[(r['language'],r['period'],r['office'])].append(r)
    selected=[]
    while len(selected)<limit and any(groups.values()):
        for k in sorted(groups):
            if groups[k] and len(selected)<limit:selected.append(groups[k].pop(0))
    passages,audit=acquire(selected)
    results=[]
    for topic,queries in QUERIES.items():
        for lang,q in queries.items():
            subset=[r for r in passages if r['language']==lang]
            for rank,row in enumerate(retrieve(subset,q),1):
                results.append(dict(row,topic=topic,rank=rank,relevance='',speaker='',stance='',speech_act='',review_notes=''))
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    fields=['topic','rank','similarity','source','document_id','language','period','publication_date','office','selector','locator','text_sha256','relevance','speaker','stance','speech_act','review_notes']
    for name in ('retrieval_reviewer_a.csv','retrieval_reviewer_b.csv'):
        with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(results)
    (out/'audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    summary={'selected_documents':len(selected),'indexed_documents':sum(x['status']=='indexed' for x in audit),'indexed_passages':len(passages),'candidate_passages':len(results),'status_counts':dict(Counter(x['status'] for x in audit)),'candidate_counts':dict(Counter(r['topic']+'_'+r['language'] for r in results)),'reviewed_relevance_labels':0,'method':'within-language character TF-IDF cosine; retrieval only'}
    (out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True)
    if not results:raise ValueError('No candidate passages retrieved')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input_csv');p.add_argument('out');p.add_argument('--limit',type=int,default=60)
    a=p.parse_args()
    if not 1<=a.limit<=120:p.error('limit must be 1–120')
    run(a.input_csv,a.out,a.limit)
