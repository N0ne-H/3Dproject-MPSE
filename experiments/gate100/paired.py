"""Aggregate gate100 metrics into medians and paired soft-minus-ungated deltas.

Inputs: ``runs/gate100/metrics.csv``, ``manifest.json``, ``runs/*.{json,npy}``,
``GATE100_INPUT``, and optional ``budget120.csv``.
Outputs: ``runs/gate100/medians.csv``, ``paired60.csv``, and ``paired120.csv``.
Also asserts manifest SHA-256 digests and matched initial pair/slot layouts.
"""
from run100 import *
import pandas as pd
d=pd.read_csv(ROOT/'metrics.csv')
assert len(d)==38 and not d.duplicated(['base','method','seed']).any()
assert (d.groupby('base').cloud_n.nunique()==1).all()
assert not d[['ate','px50','px90','auc30','nn50','reverse50']].isna().any().any()
assert (d.cost.dropna()<=d.cost0.dropna()+1e-9).all()
assert len(list(OUT.glob('*.npy')))==36
man=json.loads((ROOT/'manifest.json').read_text())
for f,h in man['inputs'].items(): assert digest(SRC/f)==h
for f,h in man['code'].items(): assert digest(Path(f))==h
for b in BACKBONES:
    for pre in ['', 'multi_']:
        for seed in range(3):
            s,u=[json.loads((OUT/f'{b}__{pre}{m}__{seed}.json').read_text())['info'] for m in ('soft_p3d','uncond_p3d_cauchy')]
            assert [(p[0],p[1],p[3]) for p in s['pair_weights']]==[(p[0],p[1],p[3]) for p in u['pair_weights']]
d['drop_pct']=100*(1-d.cost/d.cost0)
med=d.groupby(['base','method'])[['ate','auc30','px50','px90','nn50','nn90','reverse50','reverse90','edges','components','seconds','drop_pct']].median()
med.to_csv(ROOT/'medians.csv',encoding='utf-8-sig')
def paired(d,budget,cols):
    ds=[]
    for b,q in d.groupby('base'):
        for prefix in ['','multi_']:
            a=q[q.method==prefix+'soft_p3d'].set_index('seed')
            u=q[q.method==prefix+'uncond_p3d_cauchy'].set_index('seed')
            assert set(a.index)==set(u.index)=={0,1,2}
            z=a[cols]-u[cols]
            z.insert(0,'pairs',prefix or 'legacy')
            z.insert(0,'base',b)
            z.insert(0,'budget',budget)
            ds.append(z.reset_index())
    df=pd.concat(ds,ignore_index=True)
    df.to_csv(ROOT/f'paired{budget}.csv',encoding='utf-8-sig',index=False)
    win=df[cols]<0
    win['auc30']=df.auc30>0
    print(budget,win.sum().to_dict())
    print(win.groupby([df.base,df.pairs]).sum().to_string())
    print('both',sum(win.ate&win.px50),'unconverged',sum(d.converged==False))
    print('deltas',df[cols].median().round(6).to_dict())
cols=['ate','auc30','px50','px90']
paired(d,60,cols+['nn50','reverse50'])
if (ROOT/'budget120.csv').exists():
    d2=pd.read_csv(ROOT/'budget120.csv')
    assert len(d2)==24
    paired(d2,120,cols)
    print(d2.groupby(['base','method'])[['ate','px50','n_eval']].median().round(6).to_string())
