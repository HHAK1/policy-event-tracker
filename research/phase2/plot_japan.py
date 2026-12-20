"""Render reported event-study coefficients and diagnostics, no smoothing."""
import json,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(sys.argv[1]);out=Path(sys.argv[2]);d=json.loads(p.read_text())
plt.rcParams.update({'font.family':'serif','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(1,2,figsize=(9,3.8))
r=d['primary'];a=axs[0]
if r['status']=='estimated':
 c=sorted(r['coefs']+[{'year':r['reference'],'beta':0,'lo':0,'hi':0}],key=lambda x:x['year'])
 a.errorbar([v['year'] for v in c],[v['beta'] for v in c],yerr=[[v['beta']-v['lo'] for v in c],[v['hi']-v['beta'] for v in c]],fmt='o',ms=4,color='#154360',capsize=3)
 a.axvline(2010.5,color='#b86b32',ls='--');a.axhline(0,color='grey',lw=.8);a.set(xticks=[2006,2008,2010,2011,2013,2015],xlabel='Year (2010 reference)',ylabel='Log points per 10 pp prior Japan share',title='World import values')
else:a.text(.5,.5,r['reason'],ha='center',transform=a.transAxes)
b=axs[1];co=d['coverage']['japan_exports'];labels=sorted(co);vals=[100*(co[k]['2011']/co[k]['2010']-1) if '2011' in co[k] and '2010' in co[k] else float('nan') for k in labels]
b.barh(labels,vals,color=['#b86b32' if x<0 else '#154360' for x in vals]);b.axvline(0,color='grey',lw=.7);b.set(title='Japan world exports, 2010–11',xlabel='Change in nominal USD (%)',ylabel='HS4 product')
fig.tight_layout();fig.savefig(out/'japan_event_study.pdf')
