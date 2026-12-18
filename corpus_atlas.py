"""Corpus-scale descriptive analysis of archived official listing anchors, NOT full speeches.

The deduplication unit is host + language-neutral path; names and topics are
conservative lexical matches. NMF is exploratory, fit separately per language.
Only generated aggregates and source-linked metadata are published.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlsplit
from corpus_audit import url_family

# Explicit bilingual alias dictionary. Armenian suffix allowance applies to a
# matched stem only, to accommodate inflection; all regexes begin at a boundary.
ENTITIES = [
    ('pashinyan','Nikol Pashinyan','Նիկոլ Փաշինյան','person',r'pashinyan',r'փաշինյան\w*'),
    ('sargsyan','Serzh Sargsyan','Սերժ Սարգսյան','person',r'serzh\s+sarg(?:s|ss)yan|serzh\s+sarkis(?:s)?ian',r'սերժ\s+սարգսյան\w*'),
    ('kocharyan','Robert Kocharyan','Ռոբերտ Քոչարյան','person',r'robert\s+kocharyan|robert\s+kocharian',r'ռոբերտ\s+քոչարյան\w*'),
    ('sarkissian','Armen Sarkissian','Արմեն Սարգսյան','person',r'armen\s+sarkis(?:s)?ian|armen\s+sargsyan',r'արմեն\s+սարգսյան\w*'),
    ('khachaturyan','Vahagn Khachaturyan','Վահագն Խաչատուրյան','person',r'vahagn\s+khachatur(?:y|i)an',r'վահագն\s+խաչատուրյան\w*'),
    ('mirzoyan','Ararat Mirzoyan','Արարատ Միրզոյան','person',r'ararat\s+mirzoyan',r'արարատ\s+միրզոյան\w*'),
    ('putin','Vladimir Putin','Վլադիմիր Պուտին','person',r'putin',r'պուտին\w*'),
    ('aliyev','Ilham Aliyev','Իլհամ Ալիև','person',r'(?:ilham\s+aliyev|ilham\s+aliev)',r'իլհամ\s+ալի(?:և|եւ)\w*'),
    ('macron','Emmanuel Macron','Էմանուել Մակրոն','person',r'macron',r'մակրոն\w*'),
    ('erdogan','Recep Tayyip Erdoğan','Ռեջեփ Թայիփ Էրդողան','person',r'erdo[ğg]an',r'էրդողան\w*'),
    ('lavrov','Sergey Lavrov','Սերգեյ Լավրով','person',r'lavrov',r'լավրով\w*'),
    ('michel','Charles Michel','Շառլ Միշել','person',r'charles\s+michel',r'շառլ\s+միշել\w*'),
    ('eu','European Union','Եվրոպական միություն','institution',r'european\s+union|apweu',r'եվրոպական\s+միությ\w*|եւրոպական\s+միությ\w*|apweu'),
    ('csto','CSTO','ՀԱՊԿ','institution',r'csto|collective\s+security\s+treaty\s+organization',r'հապկ\w*|հավաքական\s+անվտանգության\s+պայմանագրի\s+կազմակերպությ\w*'),
    ('eaeu','EAEU','ԵԱՏՄ','institution',r'eaeu|eurasian\s+economic\s+union',r'եատմ\w*|եվրասիական\s+տնտեսական\s+միությ\w*'),
    ('osce','OSCE','ԵԱՀԿ','institution',r'osce|organization\s+for\s+security\s+and\s+co.operation\s+in\s+europe',r'եահկ\w*'),
    ('un','United Nations','ՄԱԿ','institution',r'united\s+nations|apwun',r'apwun|միավորված\s+ազգերի\s+կազմակերպությ\w*'),
    ('nato','NATO','ՆԱՏՕ','institution',r'nato',r'նատօ\w*|նատո\w*'),
    ('worldbank','World Bank','Համաշխարհային բանկ','institution',r'world\s+bank',r'համաշխարհային\s+բանկ\w*'),
    ('imf','IMF','ԱՄՀ','institution',r'imf|international\s+monetary\s+fund',r'ամհ(?:ի|ը|ում|ից)?|արժույթի\s+միջազգային\s+հիմնադրամ\w*'),
]
TOPICS = [
    ('karabakh','Karabakh / Artsakh','Ղարաբաղ / Արցախ',r'nagorno[-\s]karabakh|karabakh|artsakh',r'արցախ\w*|ղարաբաղ\w*'),
    ('peace','Peace & negotiations','Խաղաղություն և բանակցություններ',r'peace\s+(?:treaty|agreement|process|talks)|ceasefire|negotiations?',r'խաղաղության\s+(?:պայմանագր\w*|համաձայնագր\w*|գործընթաց\w*)|հրադադար\w*|բանակց\w*'),
    ('border','Borders & connectivity','Սահմաններ և հաղորդակցություն',r'border\s+(?:delimitation|demarcation|security)|delimitation|demarcation|crossroads\s+of\s+peace|unblock(?:ing)?',r'սահմանազատ\w*|սահմանագծ\w*|խաղաղության\s+խաչմերուկ\w*|ապաշրջափակ\w*'),
    ('defence','Defence & security','Պաշտպանություն և անվտանգություն',r'defen[cs]e|military|armed\s+forces|security\s+council|security\s+cooperation',r'պաշտպանությ\w*|ռազմական\w*|զինված\s+ուժ\w*|անվտանգության\s+խորհրդ\w*'),
    ('economy','Economy & investment','Տնտեսություն և ներդրումներ',r'econom(?:y|ic|ics)|investment[s]?|business(?:es)?|trade',r'տնտես\w*|ներդր\w*|գործարար\w*|առեւտր\w*|առևտր\w*'),
    ('social','Social policy & wages','Սոցիալական քաղաքականություն',r'pension[s]?|minimum\s+wage|social\s+protection|social\s+assistance|poverty',r'կենսաթոշակ\w*|նվազագույն\s+աշխատավարձ\w*|սոցիալական\s+(?:պաշտպանությ\w*|աջակցությ\w*)|աղքատ\w*'),
    ('education','Education & research','Կրթություն և գիտություն',r'education|universit(?:y|ies)|science|research|school[s]?',r'կրթ\w*|համալսարան\w*|գիտությ\w*|գիտական\w*|դպրոց\w*'),
    ('governance','Elections & reform','Ընտրություններ և բարեփոխումներ',r'election[s]?|referendum|constitutional\s+reform|judicial\s+reform|anti.corruption',r'ընտրությ\w*|հանրաքվե\w*|սահմանադրական\s+բարեփոխ\w*|դատական\s+բարեփոխ\w*|հակակոռուպց\w*'),
    ('health','Health & pandemic','Առողջություն և համավարակ',r'health(?:care)?|covid(?:-19)?|pandemic|coronavirus',r'առողջապահ\w*|համավարակ\w*|կորոնավիրուս\w*|քովիդ\w*'),
    ('eu_policy','European integration','Եվրոպական ինտեգրում',r'european\s+union|apweu\s+(?:accession|integration|partnership|mission)|visa\s+liberali[sz]ation|cepa',r'եվրոպական\s+միությ\w*|եւրոպական\s+միությ\w*|apweu\s+(?:անդամակց\w*|գործընկեր\w*|առաքելությ\w*)|վիզաների\s+ազատականաց\w*'),
]
def normalized(s):
    return unicodedata.normalize('NFKC', s).casefold().replace('’',"'").replace('‐','-').replace('‑','-')

# The Armenian ligature casefolds to եւ. Don't match short Armenian acronyms as
# arbitrary prefixes (e.g. ՄԱԿ is not the first letters of every surface word).
def pattern(s):
    return re.compile(r'(?<!\w)(?:'+normalized(s)+r')(?!\w)')
ENTITY_PATTERNS=[(x[0],pattern(x[4]),pattern(x[5])) for x in ENTITIES]
TOPIC_PATTERNS=[(x[0],pattern(x[3]),pattern(x[4])) for x in TOPICS]

def tags(s, lang, dictionary):
    # ԵՄ lowercased is also the Armenian verb “I am”. Match acronym case first.
    for acronym, marker in ((('EU' if lang=='en' else 'ԵՄ'),'apweu'),
                            (('UN' if lang=='en' else 'ՄԱԿ'),'apwun')):
        s=re.sub(r'(?<!\w)'+acronym+r'(?!\w)',marker,s)
    s=normalized(s); col=1 if lang=='en' else 2
    return [x[0] for x in dictionary if x[col].search(s)]

def inventory(rows):
    grouped=defaultdict(list)
    seen=set()
    for r in sorted(rows,key=lambda x:x['source']):
        u=urlsplit(r['source'])
        if u.scheme!='https' or u.hostname not in ('www.president.am','www.primeminister.am'):
            raise ValueError('Nonarchive URL')
        if r['source'] in seen: raise ValueError('Duplicate URL')
        seen.add(r['source'])
        if r['language'] not in ('en','hy'): raise ValueError('Unexpected language')
        date.fromisoformat(r['publication_date'])
        if not r['headline'].strip(): raise ValueError('Blank anchor')
        if r['text_origin']!='anchor': raise ValueError('Unknown text scope')
        if r['office']!=('pm' if u.hostname=='www.primeminister.am' else 'president'):
            raise ValueError('Inconsistent source office')
        fam=url_family(r['source'])
        grouped[fam].append(r)
    families=[]
    for fam, editions in sorted(grouped.items()):
        meta={(r['publication_date'],r['office'],r['section']) for r in editions}
        if len(meta)!=1 or len({r['language'] for r in editions})!=len(editions):
            raise ValueError('Ambiguous URL family: '+fam)
        day,office,section=next(iter(meta))
        families.append({'id':hashlib.sha256(fam.encode()).hexdigest()[:20],
                         'date':day,'office':office,'section':section,
                         'editions':[{'source':r['source'],'language':r['language'],
                                      'entities':tags(r['headline'],r['language'],ENTITY_PATTERNS),
                                      'topics':tags(r['headline'],r['language'],TOPIC_PATTERNS)}
                                     for r in sorted(editions,key=lambda r:r['language'])]})
    return families

def aggregate(families, language='all', office='all', section='all', start='2008-01-01', end='9999-12-31'):
    n=0; entity=Counter(); topics=Counter(); edges=Counter(); years=Counter()
    for f in families:
        if not start<=f['date']<=end or office not in ('all',f['office']) or section not in ('all',f['section']):continue
        editions=[r for r in f['editions'] if language in ('all',r['language'])]
        if not editions:continue
        n+=1; years[f['date'][:4]]+=1
        e=sorted({v for r in editions for v in r['entities']}); t={v for r in editions for v in r['topics']}
        entity.update(e);topics.update(t)
        edges.update((a,b) for i,a in enumerate(e) for b in e[i+1:])
    return {'families':n,'entities':dict(entity),'topics':dict(topics),'years':dict(years),
            'edges':[{'a':a,'b':b,'count':c,'lift':round(c*n/(entity[a]*entity[b]),6)} for (a,b),c in sorted(edges.items(),key=lambda x:(-x[1],x[0]))]}

HY_STOP='եւ և ու է են էր էրի ի որ որը որոնք հետ համար նաեւ նաեւ կողմից մասին այս այդ այն որպես մի իր իրենք մեր ձեր նա մենք դուք իրենց ինչպես ինչ երբ իսկ նաեւ նաեւ վրա դեպի այսօր տեղի ունեցել ՀՀ նախագահ նախագահը վարչապետ վարչապետը հանրապետության հայաստանի հայաստան'.casefold().split()
def discover(rows,lang,k=8):
    import numpy as np
    import sklearn
    from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
    from sklearn.decomposition import NMF
    from scipy.optimize import linear_sum_assignment
    import warnings
    from sklearn.exceptions import ConvergenceWarning
    docs=sorted((r for r in rows if r['language']==lang),key=lambda r:r['source'])
    if len(docs)<30:raise ValueError('Too few documents for topic discovery')
    stop=list(sorted(ENGLISH_STOP_WORDS|{'said','president','prime','minister','armenia','armenian','republic','today','mr','mrs','met','meeting'})) if lang=='en' else sorted(set(HY_STOP))
    # Fit to exactly the text already published in the archive (400 characters).
    vec=TfidfVectorizer(ngram_range=(1,2),min_df=5,max_df=.60,max_features=16000,
                        stop_words=stop,token_pattern=r'(?u)\b[^\W\d_]{3,}\b',sublinear_tf=True,
                        preprocessor=normalized)
    x=vec.fit_transform([r['headline'] for r in docs])
    terms=vec.get_feature_names_out()
    models=[]
    for seed in (42,43):
        model=NMF(n_components=k,init='nndsvdar' if seed==42 else 'random',solver='cd',random_state=seed,max_iter=400,tol=0.0005)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always',ConvergenceWarning)
            w=model.fit_transform(x)
        converged=not any(issubclass(a.category,ConvergenceWarning) for a in caught)
        # Normalize component L2 norms before comparing per-document activations;
        # compensates arbitrary factor scaling.
        w=w*np.linalg.norm(model.components_,axis=1)
        top=[list(terms[np.argsort(-h,kind='stable')[:12]]) for h in model.components_]
        models.append((w,top,model.n_iter_,converged,float(model.reconstruction_err_)))
    w,top,iters,conv,error=models[0];other=models[1][1]
    matrix=np.array([[len(set(a[:10])&set(b[:10]))/len(set(a[:10])|set(b[:10])) for b in other] for a in top])
    aa,bb=linear_sum_assignment(-matrix)
    stability={int(i):float(matrix[i,j]) for i,j in zip(aa,bb)}
    sums=w.sum(axis=1); valid=sums>1e-12; chosen=w.argmax(axis=1)
    groups=[]
    for i,words in enumerate(top):
        idx=[j for j in range(len(docs)) if valid[j] and chosen[j]==i]
        sample=sorted(idx,key=lambda j:(-w[j,i],docs[j]['source']))[:5]
        groups.append({'id':i,'terms':words,'count':len(idx),'stability':round(stability[i],6),
                       'examples':[{'source':docs[j]['source'],'date':docs[j]['publication_date']} for j in sample],
                       'years':dict(sorted(Counter(docs[j]['publication_date'][:4] for j in idx).items()))})
    return {'language':lang,'documents':len(docs),'assigned':int(valid.sum()),'unassigned':int((~valid).sum()),
            'features':len(terms),'topics':groups,'mean_stability':round(sum(stability.values())/k,6),
            'iterations':[iters,models[1][2]],'converged':[conv,models[1][3]],
            'relative_reconstruction_error':round(error/float(np.sqrt(x.multiply(x).sum())),6),
            'sklearn':sklearn.__version__}

def corpus_fingerprint(rows):
    # Exclude VADER tone: the graph and topic model never consume it.
    fields=('source','office','language','section','publication_date','headline','text_origin')
    payload=[{k:r[k] for k in fields} for r in sorted(rows,key=lambda x:x['source'])]
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def compile_atlas(rows, with_ml=True):
    families=inventory(rows)
    agg=aggregate(families)
    result={'schema':'apw-corpus-atlas-v1','source_run':49716329485,
            'anchor_chars':400,'input_sha256':corpus_fingerprint(rows),'editions':len(rows),'families_count':len(families),
            'paired_families':sum(len(f['editions'])>1 for f in families),
            'earliest':min(f['date'] for f in families),'latest':max(f['date'] for f in families),
            'entities':[dict(id=x[0],en=x[1],hy=x[2],kind=x[3]) for x in ENTITIES],
            'topics':[dict(id=x[0],en=x[1],hy=x[2]) for x in TOPICS],
            'families':families,'overall':agg,
            'model': [discover(rows,l) for l in ('en','hy')] if with_ml else []}
    return result

def verify_atlas(rows, result, frozen=True):
    expected=compile_atlas(rows,with_ml=False)
    for k,value in expected.items():
        if k!='model' and result.get(k)!=value:raise ValueError('Corpus mismatch: '+k)
    if frozen and (result['editions'],result['families_count'],result['paired_families'])!=(10937,6190,4747):
        raise ValueError('Unexpected frozen archive inventory')
    by_source={r['source']:r for r in rows}
    if {m['language'] for m in result['model']}!={'en','hy'}:raise ValueError('Missing model')
    for m in result['model']:
        language=m['language']
        count=sum(r['language']==language for r in rows)
        if m['documents']!=count or m['assigned']+m['unassigned']!=count:raise ValueError('Model coverage mismatch')
        if len(m['topics'])!=8 or sum(t['count'] for t in m['topics'])!=m['assigned']:raise ValueError('Model assignment mismatch')
        if not 0<=m['mean_stability']<=1 or not 0<=m['relative_reconstruction_error']<=1.01:raise ValueError('Invalid model diagnostics')
        for t in m['topics']:
            if not 0<=t['stability']<=1 or sum(t['years'].values())!=t['count']:raise ValueError('Topic stability or date mismatch')
            for e in t['examples']:
                r=by_source[e['source']]
                if r['language']!=language or r['publication_date']!=e['date']:raise ValueError('Model source mismatch')
    return True

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('publications');p.add_argument('output');p.add_argument('--verify',action='store_true')
    a=p.parse_args()
    rows=json.loads(Path(a.publications).read_text(encoding='utf-8'))
    if a.verify:
        verify_atlas(rows,json.loads(Path(a.output).read_text(encoding='utf-8')))
        print('Archive fingerprint, family inventory, co-mention counts, model coverage and sample links verified.')
        return
    result=compile_atlas(rows)
    Path(a.output).write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    print({k:result[k] for k in ('editions','families_count','paired_families','earliest','latest')})
    print('top edges:',result['overall']['edges'][:8])
    for m in result['model']: print(m['language'],m['documents'],m['assigned'],m['mean_stability'],m['converged'],[(t['count'],t['terms'][:5]) for t in m['topics']])
if __name__=='__main__':main()
