"""Rebuild manuscript figures from archived derived outputs, not raw restricted data."""
from pathlib import Path
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
P=ROOT/'evidence/research/identification'
OUT=ROOT/'figures'; OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#293749','axes.edgecolor':'#a0afba','xtick.color':'#293749','ytick.color':'#293749','axes.titleweight':'bold','figure.facecolor':'white','axes.grid':True,'grid.alpha':.22,'axes.axisbelow':True})
BLUE='#235d83'; TEAL='#188779'; ORANGE='#c46a35'; GREY='#89969e'
def rd(f): return pd.read_csv(P/f)
def save(fig,n):
 fig.tight_layout(); fig.savefig(OUT/(n+'.pdf'),bbox_inches='tight'); plt.close(fig)
def line(ax,x,y,label,color,**kwargs): ax.plot(x,y,marker='o',label=label,color=color,linewidth=2,**kwargs)
d=rd('intermediation/summary.csv').query('country==51 and year>=2012');fig,ax=plt.subplots(figsize=(7,3.55))
line(ax,d.year,(d.v_x_ru+d.v_x_other)/1e6,'All exports',BLUE);line(ax,d.year,d.v_x_ru/1e6,'Exports to Russia',TEAL);line(ax,d.year,d.overlap/1e6,'Overlap screen',ORANGE);ax.axvline(2022,color=GREY,ls='--');ax.set_ylabel('Nominal USD billion');ax.legend(frameon=False,ncol=3,loc='upper left');save(fig,'trade')
f=rd('complexity_validation/fixed_scores.csv').query('iso=="ARM" and discount==1');fig,ax=plt.subplots(figsize=(7,3.5));line(ax,f.year,f.gross,'Gross basket',BLUE);line(ax,f.year,f.adjusted,'Full overlap discount',ORANGE);ax.fill_between(f.year,f.gross,f.adjusted,color='#bacfd6',alpha=.6);ax.axvline(2022,color=GREY,ls='--');ax.set_ylabel('Fixed HS2 PCI score');ax.legend(frameon=False);save(fig,'complexity')
a=rd('complexity_validation/armenia_sector_gap_change.csv');k=a.head(6).copy();labs=['71 Precious metals/stones','85 Electrical equipment','84 Machinery','87 Vehicles','26 Ores','90 Instruments','All other chapters'];v=list(k.change)+[a.change.iloc[6:].sum()];fig,ax=plt.subplots(figsize=(7,3.5));ax.barh(labs[::-1],v[::-1],color=[GREY]+[TEAL]*2+[BLUE]*4);ax.set_xlabel('Contribution to change in sophistication gap');ax.bar_label(ax.containers[0],fmt='%.3f',padding=3,fontsize=9);ax.set_xlim(0,.29);save(fig,'attribution')
d=rd('complexity_validation/fixed_scores.csv').query('year in [2021,2022,2023] and discount==1');fig,ax=plt.subplots(figsize=(7,3.5))
for iso,g in d.groupby('iso'):
 line(ax,g.year,g.gap,iso,ORANGE if iso=='ARM' else ('#6a9fbd' if iso in ['KAZ','KGZ'] else GREY),alpha=1 if iso=='ARM' else .75)
ax.set_xticks([2021,2022,2023]);ax.set_ylabel('Gross minus adjusted score');ax.legend(ncol=4,frameon=False);save(fig,'comparators')
d=rd('complexity_validation/event_study.csv').query('discount==1');fig,ax=plt.subplots(figsize=(7,3.45));ax.errorbar(d.year,d.beta,yerr=1.96*d.se_hc3,fmt='o',color=BLUE,capsize=3);ax.scatter([2021],[0],facecolors='none',edgecolors=BLUE);ax.axhline(0,color=GREY);ax.axvline(2021.5,color=GREY,ls='--');ax.set_ylabel('EAEU × year coefficient');ax.set_xticks(range(2012,2024,2));save(fig,'gap_event')
d=rd('domestic_trade_comparison/comparison.csv').query('isic in [26,27,28,29]');u=rd('unido_panel/armenia_growth.csv').query('industry in [26,27,28,29] and variable in [4,14]').pivot(index='industry',columns='variable',values='growth_2021_23');fig,ax=plt.subplots(figsize=(7,3.7))
x=np.arange(4); ax.bar(x-.26,np.log1p(d.export_growth),.26,label='Gross export proxy',color=BLUE);ax.bar(x,np.log1p(d.conditional_real_production_growth),.26,label='Conditional production indices',color=TEAL);ax.bar(x+.26,np.log1p(u[4]),.26,label='UNIDO employment',color=ORANGE);ax.axhline(0,color=GREY);ax.set_xticks(x,['26 Electronics','27 Electrical','28 Machinery','29 Vehicles']);ax.set_ylabel('Log ratio, 2023 / 2021');ax.legend(frameon=False,fontsize=8,ncol=1);save(fig,'domestic')
d=rd('statutory_industrial/employment.csv');fig,ax=plt.subplots(figsize=(7,3.4));xx=np.arange(len(d));ax.errorbar(d.beta,xx,xerr=1.96*d.se,fmt='o',color=BLUE,capsize=4);ax.axvline(0,color=GREY);ax.set_yticks(xx,[f'{a}–{b}' for a,b in zip(d.start,d.end)]);ax.invert_yaxis();ax.set_xlabel('Log employment change coefficient; normal 95% interval');save(fig,'statutory')
d=rd('industrial_external_shocks/estimates.csv').query('period=="post"');fig,ax=plt.subplots(figsize=(7,3.5));ax.errorbar(d.beta,np.arange(len(d)),xerr=1.96*d.se,fmt='o',color=BLUE,capsize=4);ax.axvline(0,color=GREY);ax.set_yticks(np.arange(len(d)),[{'04':'Employment','01':'Establishments','14':'Output','20':'Value added','21':'Capital formation'}[f'{i:02}'] for i in d.variable]);ax.invert_yaxis();ax.set_xlabel('Reduced-form coefficient; normal 95% interval');save(fig,'industrial')
d=rd('sanctions/deadline_results.csv').query('year==2022 and Coefficient=="post" and model=="zero_assumed_ppml"');fig,ax=plt.subplots(figsize=(7,3.6));ax.errorbar(d.Estimate,np.arange(len(d)),xerr=[d.Estimate-d['2.5%'],d['97.5%']-d.Estimate],fmt='o',color=BLUE,capsize=3);ax.set_yticks(np.arange(len(d)),d.partner.map({'AM':'Armenia','GE':'Georgia','KG':'Kyrgyzstan','KZ':'Kazakhstan','MD':'Moldova','RU':'Russia'}));ax.axvline(0,color=GREY);ax.set_xlabel('PPML log-link coefficient, reported interval');ax.invert_yaxis();save(fig,'deadline')
d=rd('export_survival/survival_summary.csv').query('exporter==51 and threshold==10 and cohort>=2017 and cohort<=2022');fig,ax=plt.subplots(figsize=(7,3.4));
for region,g in d.groupby('region'): line(ax,g.cohort,g.survival1*100,region,BLUE if region=='Russia' else ORANGE)
ax.set_ylabel('One-year presence (%)');ax.set_ylim(0,85);ax.legend(frameon=False);save(fig,'survival')
d=rd('sanctions/capacity_risk_holdout.csv');m=d.groupby('model').gross_loss.mean();a=d.query('exporter==51').groupby('model').gross_loss.mean();fig,ax=plt.subplots(figsize=(7,3.3));x=np.arange(3);keys=['historical','gross_risk','substitution_risk'];ax.bar(x-.18,m[keys]*100,.36,color=BLUE,label='Seven-country mean');ax.bar(x+.18,a[keys]*100,.36,color=ORANGE,label='Armenia');ax.set_xticks(x,['Historical','Gross-risk','Substitution-risk']);ax.set_ylabel('Mean held-out gross loss (%)');ax.legend(frameon=False);ax.set_ylim(0,33);save(fig,'holdout')
# Source: exact published repository snapshot table (RESULTS_SNAPSHOT.md).
caps=[0,10,20,25,30,35,40,45];values=[[821.605365,665.532884,470.442284,353.387923,219.611511,65.254113,0,0],[757.147330,593.912845,389.869740,267.443877,127.528605,0,0,0],[716.908409,549.202934,339.571089,213.791982,70.044432,0,0,0],[644.856072,469.144781,249.505668,117.722200,0,0,0,0]]
fig,ax=plt.subplots(figsize=(7,3.5))
for val,l,c in zip(values,['1× historical peak','1.25×','1.5×','2×'],[BLUE,TEAL,ORANGE,GREY]):line(ax,caps,val,l,c)
ax.set_ylabel('Potential gross shortfall (USD m)');ax.set_xlabel('Maximum Russian export share (%)');ax.legend(frameon=False,ncol=2);save(fig,'frontier')
# Verify headline arithmetic from the exact source output.
s=rd('complexity_validation/fixed_scores.csv').query('iso=="ARM" and discount==1').set_index('year')
assert abs((s.loc[2023,'gap']-s.loc[2021,'gap'])-rd('complexity_validation/armenia_sector_gap_change.csv').change.sum())<1e-10
assert abs((s.loc[2023,'gross']-s.loc[2023,'adjusted'])-s.loc[2023,'gap'])<1e-10
print('Generated',len(list(OUT.glob('*.pdf'))),'figures; exact sector addition checked.')
