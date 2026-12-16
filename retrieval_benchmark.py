"""Small diagnostic using curated case IDs as weak relevance proxies, not ground truth."""
import json
from historical import load_history

def benchmark(rows):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    from statistics import mean
    # Fit unsupervised only on available candidate summaries for each query.
    measures={}
    for name,kwargs in [('word',dict(ngram_range=(1,2))),('char',dict(analyzer='char',ngram_range=(3,5)))]:
        observations=[]
        for q in rows:
            candidates=[r for r in rows if r['event_date']>q['event_date']]
            relevant={r['id'] for r in candidates if r['case_id']==q['case_id']}
            if not relevant:continue
            model=TfidfVectorizer(**kwargs);matrix=model.fit_transform([r['description'] for r in candidates])
            scores=cosine_similarity(model.transform([q['description']]),matrix).ravel()
            ranked=sorted(range(len(candidates)),key=lambda i:(-scores[i],candidates[i]['id']))
            retrieved=[candidates[i]['id'] for i in ranked]
            observations.append({'query_id':q['id'],'relevant_count':len(relevant),'recall_at_3':len(set(retrieved[:3])&relevant)/len(relevant),'recall_at_5':len(set(retrieved[:5])&relevant)/len(relevant),'reciprocal_rank':1/next(i for i,v in enumerate(retrieved,1) if v in relevant)})
        measures[name]={'queries':len(observations),'mean_recall_at_3':mean(x['recall_at_3'] for x in observations),'mean_recall_at_5':mean(x['recall_at_5'] for x in observations),'mrr':mean(x['reciprocal_rank'] for x in observations),'per_query':observations}
    return {'relevance_proxy':'same manually coded case, later date; not contradiction or stance relevance','records':len(rows),'results':measures}

if __name__=='__main__':print(json.dumps(benchmark(load_history()),indent=2))
