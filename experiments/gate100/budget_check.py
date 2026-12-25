"""Retry unconverged soft/ungated gate100 runs at max_nfev=120.

Inputs: ``runs/gate100/runs/*.{json,npy}`` and ``evaluation_observations.npy``
(produced by ``run100.py`` and ``score100.py``), plus ``GATE100_INPUT``.
Outputs: ``runs/gate100/budget120/*.{json,npy}`` and ``budget120.csv``.
"""
from run100 import *
import run100 as orig
import shutil
orig.OUT=ROOT/'budget120'
orig.CONFIG=dict(CONFIG,max_nfev=120)
def recalc(row):
    # Keep this wrapper: on Windows spawn, workers re-execute __mp_main__ at
    # import time to pick up the OUT/CONFIG overrides above; passing orig.task
    # directly would bypass those overrides.
    return orig.task(row)
if __name__=='__main__':
    orig.OUT.mkdir(exist_ok=True)
    pending=[]
    for f in OUT.glob('*.json'):
        r=json.loads(f.read_text())
        if r['method'] in ('gated_p3d','multi_gated_p3d'): continue
        if r['info']['converged']:
            for src in [f,f.with_suffix('.npy')]:
                shutil.copyfile(src,orig.OUT/src.name)
        else:
            pending.append((r['base'],r['method'],r['seed']))
    print('retry',len(pending),flush=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        for result in pool.map(recalc,pending):print(result,flush=True)
    from track2 import eval_pose
    from score100 import prep_xy,reproj,save
    gt=np.load(SRC/'colmap/gate100.npy')
    obs=np.load(ROOT/'evaluation_observations.npy')
    rows=[]
    for b in BACKBONES:
        _,K,_,D,_=load(b)
        directions=prep_xy(obs,K,D)
        for f in sorted(orig.OUT.glob(b+'__*.json')):
            r=json.loads(f.read_text())
            if r['base']!=b:continue
            P=np.load(f.with_suffix('.npy'))
            ev=eval_pose.evaluate(P,gt,align='sim3')
            err=reproj(P,K,directions)
            rows.append(dict(base=b,method=r['method'],seed=r['seed'],ate=ev['ate'],auc30=ev['auc30'],px50=np.median(err),px90=np.percentile(err,90),converged=r['info']['converged'],n_eval=r['info']['n_eval']))
    assert len(rows)==24
    save(rows,ROOT/'budget120.csv')
