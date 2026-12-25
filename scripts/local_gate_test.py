"""Frozen 26-view Omega ablation. Run with python -m scripts.local_gate_test ZIP OUT."""
import argparse
import hashlib
import io
import json
import time
import zipfile
from pathlib import Path
from collections import Counter

import numpy as np
from track2 import run_l1, run_l3

# View-level labels from the contact sheet, not manually annotated pixels.
FACADE = (0, 1, 2, 9, 10)
ENTRY = (3, 4, 5, 11, 12, 13)
TUNNEL = (6, 7, 8, 14, 15, 16, 17, 18, 19, 20)
MODES = ('none', 'gated_p3d', 'multi_gated_p3d', 'soft_p3d',
         'multi_soft_p3d', 'uncond_p3d_cauchy', 'multi_uncond_p3d_cauchy')


def heldout(P, K, depth, cams, xy):
    # Each direction uses its own fixed source depth. Invalid projections
    # receive the image diagonal rather than silently dropping a hard point.
    errors = []
    h, w = depth.shape[1:]
    invalid = 0
    for a in (0, 1):
        i, j = cams[:, a], cams[:, 1-a]
        uv = xy[:, a]
        d = np.empty(len(i))
        for v in np.unique(i):
            m = i == v
            d[m] = run_l3._bilinear(depth[v], *uv[m].T)
        rays = np.linalg.solve(K[i], np.c_[uv, np.ones(len(i))][..., None])
        world = P[i,:3,:3] @ (rays * d[:,None,None]) + P[i,:3,3:]
        target = P[j,:3,:3].transpose(0,2,1) @ (world-P[j,:3,3:])
        q = (K[j] @ target)[...,0]
        good = (d > 0) & np.isfinite(q).all(1) & (q[:,2] > 1e-6)
        e = np.full(len(q), np.hypot(w,h))
        e[good] = np.linalg.norm(q[good,:2]/q[good,2:] - xy[good,1-a], axis=1)
        invalid += int((~good).sum())
        errors.append(e)
    err = np.mean(errors, axis=0)
    def cross(a,b):
        return ((np.isin(cams[:,0],a) & np.isin(cams[:,1],b)) |
                (np.isin(cams[:,1],a) & np.isin(cams[:,0],b)))
    masks = dict(all=np.ones(len(err),bool), facade_entry=cross(FACADE,ENTRY),
                 entry_tunnel=cross(ENTRY,TUNNEL), tunnel=cross(TUNNEL,TUNNEL))
    report = {}
    for name, mask in masks.items():
        x = err[mask]
        report[name] = dict(n=int(mask.sum()), median=float(np.median(x)),
                            p90=float(np.percentile(x,90)), mean=float(x.mean()))
    report['invalid_directions'] = invalid
    return report, err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('archive', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--seed', type=int, default=0)
    args = ap.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(args.archive) as z:
        raw = z.read('omega/predictions.npz')
        split = z.read('split.npz')
    a = np.load(io.BytesIO(raw), allow_pickle=False)
    s = np.load(io.BytesIO(split), allow_pickle=False)
    P = run_l1.w2c_34_to_c2w(a['w2c'])
    K, depth, conf = a['K'].astype(float), a['depth'], a['confidence']
    assert len(P)==26 and a['valid_pixels'].all()
    pts = run_l1.VGGTOmegaRunner._backproject_depth(depth,K,P)
    test = s['holdout']
    assert test.sum()==1778
    cams, xy = s['cameras'][test], s['xy'][test]
    gate = run_l3.load_gate(Path('configs/gate_thresholds.yaml'))
    assert gate.get('enabled')
    cfg = dict(stride_cap=10, max_pairs=32, feature_stride=8,
               pixels_per_pair=400, prior_weight=0.1, max_nfev=60)
    manifest = dict(config=cfg, gate=gate, seed=args.seed, ids=a['ids'].tolist(),
                    raw_sha256=hashlib.sha256(raw).hexdigest(),
                    split_sha256=hashlib.sha256(split).hexdigest())
    for multi in (False, True):
        pairs = run_l3.select_pairs(100,10,120,multi)
        manifest['multi100' if multi else 'legacy100'] = Counter(j-i for i,j in pairs)
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    np.savez(out/'observations.npz', cams=cams, xy=xy)
    for variant in MODES:
        start = time.perf_counter()
        pose, info = (P, {}) if variant=='none' else run_l3.refine_p3d(
            P, K, pts, depth, conf, gate, variant, cfg, seed=args.seed)
        seconds = time.perf_counter()-start
        metrics, errors = heldout(pose,K,depth,cams,xy)
        np.savez(out/(variant+'.npz'), c2w=pose, errors=errors)
        row = dict(method=variant, seconds=seconds, metrics=metrics, info=info)
        with (out/'results.jsonl').open('a',encoding='utf8') as f:
            f.write(json.dumps(row,allow_nan=False)+'\n')
        print(variant, round(seconds,2), info.get('graph'), metrics['all']['median'],
              metrics['entry_tunnel']['median'], flush=True)


if __name__ == '__main__':
    main()
