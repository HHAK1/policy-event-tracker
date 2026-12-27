"""Assemble the book from the preserved first edition and modular additions."""
import csv, subprocess, sys, shutil, os
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
P=Path(__file__).resolve().parent
RESEARCH=P.parent
ROOT=RESEARCH.parent
BASE=RESEARCH/'master_paper'
if not BASE.exists():BASE=ROOT/'master'
BUILD=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else P/'build'
BUILD.mkdir(parents=True,exist_ok=True)
figs=BUILD/'figures';figs.mkdir(exist_ok=True)
# Reuse old figures if present, or regenerate from existing derived inputs.
if not (BASE/'figures/complexity.pdf').exists():
    (BASE/'evidence').mkdir(exist_ok=True)
    if not (BASE/'evidence/research').exists(): (BASE/'evidence/research').symlink_to(RESEARCH,target_is_directory=True)
    subprocess.run([sys.executable,str(BASE/'figures.py')],check=True)
for f in (BASE/'figures').glob('*.pdf'):shutil.copy2(f,figs/f.name)
subprocess.run([sys.executable,str(P/'sensitivity.py')],check=True)
subprocess.run([sys.executable,str(RESEARCH/'identification/complexity_mechanisms/decompose.py')],check=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.21,'font.family':'DejaVu Sans'})
with (RESEARCH/'identification/complexity_mechanisms/armenia_sector_change_centered.csv').open() as f:
    rows={r['hs2']:r for r in csv.DictReader(f)}
codes=['85','87','84','90','71']; labels=['Electrical equipment','Vehicles','Machinery','Instruments','Precious metals/stones']
fig,ax=plt.subplots(figsize=(7.1,3.8))
y=np.arange(len(codes))
ax.barh(y-.17,[float(rows[h]['centered_change']) for h in codes],.31,label='Centered direct attribution',color='#246585')
ax.barh(y+.17,[float(rows[h]['original_change']) for h in codes],.31,label='Earlier weight-change attribution',color='#bd8a52')
ax.set_yticks(y,labels);ax.invert_yaxis();ax.axvline(0,color='#334455',lw=.8);ax.set_xlabel('Contribution to change in fixed PCI gap');ax.legend(loc='lower center',bbox_to_anchor=(.5,1.015),ncol=2,fontsize=7.6,frameon=False);fig.tight_layout();fig.savefig(figs/'centered.pdf');plt.close(fig)
with (RESEARCH/'identification/complexity_validation/fixed_scores.csv').open() as f:
    rs={int(r['year']):r for r in csv.DictReader(f) if r['iso']=='ARM' and float(r['discount'])==1}
def adj(t,d):
    r=rs[t];g=float(r['gross']);o=float(r['overlap_share']);b=(g-(1-o)*float(r['adjusted']))/o
    return (g-d*o*b)/(1-d*o)
d=np.linspace(0,1,400);fig,ax=plt.subplots(figsize=(7.1,3.4))
ax.plot(d*100,adj(2023,d)-adj(2021,d),color='#246585',lw=2.3)
ax.axhline(0,color='#555555',lw=.8);ax.axvline(82.52497,color='#bd8a52',ls='--',lw=1.2)
ax.scatter([82.52497],[0],color='#bd8a52',zorder=3);ax.annotate('Break-even: 82.5%',(82.52497,0),xytext=(48,-.10),arrowprops={'arrowstyle':'->','color':'#536b78'})
ax.set_xlabel('Share of screened overlap discounted in both years (%)');ax.set_ylabel('Adjusted score change, 2021–23');fig.tight_layout();fig.savefig(figs/'discount.pdf');plt.close(fig)
s=(BASE/'Armenia_Master_Paper.md').read_text()
s=s.replace('27 December 2026 | Master working paper, version 1.0','27 December 2026 | Research monograph, second edition')
s=s.replace('Precious metals and stones, electrical equipment, machinery and vehicles account for 88.7% of that increase.','Under the original normalized-weight attribution, precious metals and stones, electrical equipment, machinery and vehicles account for 88.7% of that increase; the second edition introduces an origin-invariant centered measure under which electrical equipment, vehicles and machinery account for 89.5% of the net increase.')
s=s.replace("This is one of the programme's strongest exact numerical results.", 'This is an exact result under the earlier normalized-weight accounting convention; the later centered attribution changes the sector interpretation without changing the aggregate.')
s=s.replace('This version adds a systematic distinction','The first edition added a systematic distinction')
s=s.replace('The current document consolidates the core research contributions','This inherited inventory consolidates the core research contributions')
# Insert overview after executive findings and before numbered chapters.
s=s.replace('# Conclusion\n', '# First-edition synthesis\n',1)
s=s.replace('# Introduction\n', (P/'programme.md').read_text()+'\n# Introduction\n',1)
# Retain the old conclusion and then add the new studies as the next chapters.
mark='# Appendix A. Research atlas and evidence inventory {-}'
s=s.replace(mark,(P/'extension.md').read_text()+'\n'+(P/'political.md').read_text()+'\n\\newpage\n'+mark,1)
s+='\n'+(P/'references.md').read_text()
# A few inherited phrases describe v1, not the current claim status.
s=s.replace('This version adds','The first edition added')
s=s.replace('The contribution is a unified, falsifiable measurement and identification framework, not the discovery of regional trade diversion or an identified causal effect on political autonomy.', 'The contribution is a unified, falsifiable measurement and identification framework, not the discovery of regional trade diversion or an identified causal effect on political autonomy. The second edition decomposes the gap increase into screened-share expansion (55.3%), screened-basket mix (40.1%) and residual mix (4.6%), and identifies a continuous equal-discount break-even at 82.5%. It develops ten connected study designs, including productive absorption, persistence, supplier spillovers, institutional complementarity, strategic adjustment and industrial policy.')
s=s.replace('The paper integrates three earlier manuscripts and archived project outputs, pinned to Git snapshot', 'The inherited empirical core integrates three earlier manuscripts and archived project outputs, pinned to Git snapshot')
s=s.replace('It does not represent a new full econometric replication.', 'New measurement analyses use the derived inputs and fixed-score extension at f2236330d430402cb279a014c5504f101f4c9099. The volume does not represent a new full econometric replication.')
s=s.replace('Sector concentration of gap | HS71, 85, 84, 87 explain 88.7% of net gap change','Sector concentration (original weighting) | HS71, 85, 84, 87 explain 88.7% of net gap change')
s=s.replace('This literature discussion synthesizes prior project readings and widely established theoretical works; it is not a systematic review or fresh full-text literature audit.', 'The first-edition discussion synthesizes prior project readings; the additional international reading list below extends it. Neither constitutes a systematic review or full-text audit.')
(BUILD/'Armenia_Master_Paper.md').write_text(s)
renderer=(BASE/'build_pdf.py').read_text()
renderer=renderer.replace('Master working paper · v1.0','Research monograph · second edition')
renderer=renderer.replace('Integrated master working paper, 27 December 2026','Integrated research monograph, second edition')
renderer=renderer.replace("'WORKING PAPER'","'RESEARCH MONOGRAPH'")
renderer=renderer.replace('Trade networks, commercial sophistication, productive capabilities, institutional shocks and the cost of adjustment: evidence from Armenia','Commercial sophistication, productive transformation and the political economy of strategic autonomy: ten connected studies with evidence from Armenia')
renderer=renderer.replace("style('toc0',fontName='SansB',fontSize=10.4,leading=14,textColor=NAVY,spaceBefore=5)","style('toc0',fontName='SansB',fontSize=10,leading=13,textColor=NAVY,spaceBefore=3)")
renderer=renderer.replace("style('toc1',fontName='Sans',fontSize=9.3,leading=12,textColor=TXT,leftIndent=18)","style('toc1',fontName='Sans',fontSize=9.1,leading=11,textColor=TXT,leftIndent=18)")
renderer=renderer.replace('Research programme on Armenia’s political economy','Ten-paper research series · Evidence and prospective protocols')
(BUILD/'build_pdf.py').write_text(renderer)
out=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else BUILD/'Armenia_Research_Monograph_V2.pdf'
subprocess.run([sys.executable,str(BUILD/'build_pdf.py'),str(out)],check=True)
print('Words:',len(s.split()))
