# Recompute the non-quantity results from the frozen transformed matrices.
import pandas as pd, numpy as np
from pathlib import Path
from run import fit
P=Path(__file__).parent/'output'; rows=[]
for name in ['value','retention','broad_value','broad_eu','broad_other']:
    w=pd.read_csv(P/f'wide-{name}.csv',dtype={'hs':str,'chapter':str}).rename(columns={str(y):y for y in range(2017,2025)})
    for label,s in [('all',w),('exclude_foil_commodities',w[~w.hs.isin(['760711','760719','760720'])&~w.chapter.isin(['26','27','71','74'])])]:
        for expo in ['treated','margin_pp']:
            a,_=fit(s,name,label,expo);rows+=a
a=pd.DataFrame(rows);b=pd.read_csv(P/'reform-estimates.csv');keys=['sample','outcome','exposure','year'];m=a.merge(b,on=keys,suffixes=('_new','_old'));assert len(m)==len(a)==140
for v in ['beta','se','lo','hi','n','clusters','p']:assert np.allclose(m[v+'_new'],m[v+'_old'],atol=1e-10)
print('Reproduced 140 value and link-retention estimates.')
