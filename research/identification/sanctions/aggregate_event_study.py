import csv,math,pathlib
p=pathlib.Path(__file__).parent
with open(p/'industrial_screen_trade.csv') as f:
    m={(int(r['year']),int(r['exporter']),int(r['candidate_code_match'])):float(r['russia_exports_thousand_usd']) for r in csv.DictReader(f)}
es=[51,268,498,688,807]
def gap(y,e):return math.log(m[y,e,1]/m[y,e,0])
with open(p/'aggregate_event_study.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['year','log_triple_contrast_vs_2019','ratio_of_ratios'])
    for y in range(2017,2024):
        d=gap(y,51)-gap(2019,51)-sum(gap(y,e)-gap(2019,e) for e in es[1:])/4
        w.writerow([y,d,math.exp(d)])
# Descriptive aggregate contrast only. Five exporters, no reliable causal inference.
