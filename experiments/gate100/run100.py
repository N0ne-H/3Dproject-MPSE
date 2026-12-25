"""Fixed paired gate100 BA runner (60-nfev budget).

Inputs: authorized ``GATE100_INPUT`` (default ``runs/gate100/input``),
``configs/gate_thresholds.yaml``, and baseline poses under ``predictions/``.
Outputs: ``runs/gate100/manifest.json``, ``arrays/``, and ``runs/*.{json,npy}``.
Invoke from the repository root; performs no git or remote writes.
"""
from pathlib import Path
import os,sys,json,time,hashlib
from concurrent.futures import ProcessPoolExecutor
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[v]='1'
import numpy as np
REPO = Path(__file__).resolve().parents[2]
if Path.cwd().resolve() != REPO:
    raise SystemExit("Run from the repository root")
sys.path.insert(0, str(REPO))
from track2 import run_l3
from PIL import Image

ROOT = REPO / 'runs' / 'gate100'
SRC = Path(os.environ.get('GATE100_INPUT', ROOT / 'input'))
OUT=ROOT/'runs'
BACKBONES=['vggt','vggt_omega']
MODES=['multi_soft_p3d','multi_uncond_p3d_cauchy','soft_p3d','uncond_p3d_cauchy','gated_p3d','multi_gated_p3d']
CONFIG=dict(max_pairs=120,stride_cap=10,feature_stride=8,pixels_per_pair=400,prior_weight=.1,max_nfev=60)
GATE=run_l3.load_gate(Path('configs/gate_thresholds.yaml'))
def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def load(b):
    p=SRC/b/'gate100.npy'
    meta=json.loads(p.with_suffix('.meta.json').read_text())
    assert meta['frame_ids']==list(range(100))
    return np.load(p),np.array(meta['intrinsics'],float),*[np.load(ROOT/'arrays'/b/(k+'.npy'),mmap_mode='r') for k in ['world_points','depth','world_points_conf']]
def init():
    OUT.mkdir(parents=True, exist_ok=True)
    assert GATE['enabled']
    files=sorted((SRC/'gate100/images').glob('*.jpg'))
    assert len(files)==100
    for f in files:
        with Image.open(f) as im:
            assert im.size==(540,960)
            im.load()
    meta=json.loads((SRC/'gate100/meta.json').read_text())
    assert len(set(meta['frame_names']))==100
    for b in BACKBONES+['colmap']:
        assert np.array_equal(np.load(SRC/b/'gate100.ids.npy'),np.arange(100))
        assert np.allclose(np.load(SRC/b/'gate100.npy'),np.load(Path('predictions')/b/'nantou/gate100.npy'))
    manifest=dict(inputs={f.relative_to(SRC).as_posix():digest(f) for f in SRC.rglob('*') if f.is_file() and f.name!='colmap_tracks.bin'},
                  code={f:digest(Path(f)) for f in ['track2/run_l3.py','track2/run_l1.py','track2/eval_pose.py']},
                  seeds=[0,1,2],config=CONFIG,gate=GATE,variants=MODES)
    old=ROOT/'manifest.json'
    if old.exists(): assert json.loads(old.read_text())==manifest
    else: old.write_text(json.dumps(manifest,indent=2))
    for b in BACKBONES:
        d=ROOT/'arrays'/b
        d.mkdir(exist_ok=True,parents=True)
        with np.load(SRC/b/'gate100.raw.npz') as a:
            for k in ['world_points','depth','world_points_conf']:
                x=a[k].astype(np.float32).squeeze()
                assert len(x)==100
                np.save(d/(k+'.npy'),x)
def task(item):
    b,v,seed=item
    name=f'{b}__{v}__{seed}'
    f=OUT/(name+'.json')
    if f.exists(): return name+' cached'
    P,K,pts,depth,conf=load(b)
    t=time.perf_counter()
    result,info=run_l3.refine_p3d(P,K,pts,depth,conf,GATE,v,CONFIG,seed=seed)
    elapsed=time.perf_counter()-t
    assert result.shape==(100,4,4) and np.isfinite(result).all()
    np.save(f.with_suffix('.npy'),result)
    f.with_suffix('.tmp').write_text(json.dumps(dict(base=b,method=v,seed=seed,seconds=elapsed,info=info),allow_nan=False))
    f.with_suffix('.tmp').replace(f)
    return (name,round(elapsed,2),info['graph'],info['n_eval'])
if __name__=='__main__':
    from concurrent.futures import as_completed
    init()
    jobs=[(b,v,seed) for seed in range(3) for v in MODES for b in BACKBONES]
    with ProcessPoolExecutor(max_workers=8) as pool:
        fs=[pool.submit(task,j) for j in jobs]
        for f in as_completed(fs): print(f.result(),flush=True)
