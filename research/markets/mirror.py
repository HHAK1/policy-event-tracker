"""EU member declarations against Armenian exports. Compare kilograms only."""
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
import json,sys,hashlib,pycountry,math
from measure import EU,parse,write
codes={pycountry.countries.get(alpha_3=k).alpha_2:k for k in sorted(EU)}
codes['EU27_2020']='EU'
def run(root,out):
    rows=[];meta=[];network=[];lanes=[]
    for p in ['760711','720270']:
        url='https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409?'+urlencode(dict(freq='A',reporter=list(codes),partner='AM',product=p,flow='1',indicators='QUANTITY_IN_100KG',sinceTimePeriod='2017',untilTimePeriod='2025'),doseq=True)
        f=root/(p+'-eu27.json')
        if not f.exists():
            with urlopen(url,timeout=60) as r:b=r.read()
            if json.loads(b).get('class')!='dataset':raise ValueError(b[:100])
            f.write_bytes(b)
        b=f.read_bytes();d=json.loads(b);idx={k:v['category']['index'] for k,v in d['dimension'].items()}
        assert d['id']==['freq','reporter','partner','product','flow','indicators','time'] and d['size']==[1,len(idx['reporter']),1,1,1,1,9]
        assert set(idx['product'])=={p} and set(idx['flow'])=={'1'} and set(idx['partner'])=={'AM'} and set(idx['indicators'])=={'QUANTITY_IN_100KG'} and not d.get('status')
        meta.append(dict(url=url,updated=d['updated'],sha256=hashlib.sha256(b).hexdigest(),absent_reporters=sorted(set(codes)-set(idx['reporter']))))
        for y in range(2017,2026):
            rr={codes[k]:d['value'].get(str(j*9+idx['time'][str(y)])) for k,j in idx['reporter'].items()}
            tot=rr.pop('EU');tot=tot*100 if tot is not None else None
            known={k:v*100 for k,v in rr.items() if v is not None}
            main='DEU' if p=='760711' else 'NLD'
            af=root/f'{p}-{y}.json'
            if not af.exists():continue
            a=parse(af.read_bytes(),p,y)
            ar=[r for r in json.loads(af.read_bytes())['data'] if r['partnerISO']==main and r['isNetWgtEstimated'] is False]
            kg=ar[0]['netWgt'] if ar else None
            amrows=[r for r in json.loads(af.read_bytes())['data'] if r['partnerISO'] in EU]
            if tot and a['eu_kg'] and not a['unassigned'] and abs(sum(known.values())-tot)<0.05:
                x={r['partnerISO']:r['netWgt']/a['eu_kg'] for r in amrows}
                z={k:v/tot for k,v in known.items()}
                tv=sum(abs(x.get(k,0)-z.get(k,0)) for k in sorted(EU))/2
                assert abs(sum(x.values())-1)<1e-8 and abs(sum(z.values())-1)<1e-8
                assert abs(tv-(1-sum(min(x.get(k,0),z.get(k,0)) for k in sorted(EU))))<1e-8
                # Post-hoc robustness check, not an assertion about transit.
                gap={k:x.get(k,0)-z.get(k,0) for k in sorted(EU)}
                for k in sorted(EU):
                    if k in x or k in z:
                        lanes.append(dict(hs6=p,year=y,country=k,am_share=x.get(k),eu_share=z.get(k),tv_contribution=abs(gap[k])/2))
                def merged(i,j):
                    return tv-(abs(gap[i])+abs(gap[j])-abs(gap[i]+gap[j]))/2
                import itertools
                best=min((merged(i,j),i,j) for i,j in itertools.combinations(sorted(EU),2))
                network.append(dict(hs6=p,eu_leader_share=max(z.values()),am_leader_share=max(x.values()),be_de_tv=merged('BEL','DEU'),minimum_pair_tv=best[0],best_pair=best[1]+'-'+best[2],year=y,armenia_leader=max(x,key=x.get),eu_leader=max(z,key=z.get),armenia_hhi=sum(v*v for v in x.values()),eu_hhi=sum(v*v for v in z.values()),allocation_tv=tv,kg_gap_over_eu=a['eu_kg']/tot-1))
            rows.append(dict(hs6=p,year=y,destination=main,eu_total_kg=tot,sum_reported_members_kg=sum(known.values()) if known else None,members_with_data=len(known),eu_member_kg=known.get(main),am_to_eu_kg=a['eu_kg'],am_to_member_kg=kg,member_share_eu_side=known[main]/tot if main in known and tot else None,member_share_am_side=kg/a['eu_kg'] if kg and a['eu_kg'] else None))
    write(out/'lanes.csv',lanes)
    write(out/'members.csv',rows)
    write(out/'network.csv',network)
    (out/'member_sources.json').write_text(json.dumps(meta,indent=2)+'\n')
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
