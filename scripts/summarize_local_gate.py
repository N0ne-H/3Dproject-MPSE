"""Aggregate paired measurements from local_gate_test; never select the best seed."""
from pathlib import Path
import sys
import csv
import hashlib
import json
import io
import zipfile
import numpy as np
from track2 import run_l1, run_l3
from scripts.local_gate_test import MODES, ENTRY, TUNNEL, heldout


def measure(P, K, depth, cams, xy):
    world = run_l1.pose_only_cloud(depth, K, P)
    pts = np.empty((len(cams), 2, 3))
    for side in range(2):
        for i in np.unique(cams[:,side]):
            take = cams[:,side]==i
            for c in range(3):
                pts[take,side,c] = run_l3._bilinear(world[i,:,:,c], *xy[take,side].T)
    assert np.isfinite(pts).all()
    return np.linalg.norm(pts[:,0]-pts[:,1], axis=1)


def main(archive, folder):
    root = Path(folder)
    with zipfile.ZipFile(archive) as z:
        raw = z.read('omega/predictions.npz')
        split = z.read('split.npz')
    a, s = (np.load(io.BytesIO(b), allow_pickle=False) for b in (raw,split))
    cams, xy = s['cameras'][s['holdout']], s['xy'][s['holdout']]
    K, depth = a['K'].astype(float), a['depth']
    m = (np.isin(cams, ENTRY).any(1) & np.isin(cams, TUNNEL).any(1))
    scale = np.median(depth[depth>0])
    rows = []
    for seed in range(3):
        d = root/f'seed{seed}'
        meta = json.loads((d/'manifest.json').read_text('utf8'))
        assert meta['raw_sha256']==hashlib.sha256(raw).hexdigest()
        assert meta['split_sha256']==hashlib.sha256(split).hexdigest()
        assert meta['seed']==seed
        records = list(map(json.loads, (d/'results.jsonl').read_text('utf8').splitlines()))
        assert tuple(r['method'] for r in records)==MODES
        for r in records:
            name, info = r['method'], r['info']
            saved = np.load(d/(name+'.npz'), allow_pickle=False)
            P = saved['c2w']
            stats, errors = heldout(P, K, depth, cams, xy)
            assert np.allclose(errors, saved['errors']) and not stats['invalid_directions']
            err3d = 100*measure(P,K,depth,cams,xy)/scale
            row = dict(method=name, seed=seed, seconds=r['seconds'])
            for key in ['all','facade_entry','entry_tunnel','tunnel']:
                for metric in ['median','p90']:
                    row[key+'_'+metric] = stats[key][metric]
            row.update(all_3d_pct=np.median(err3d), entry_tunnel_3d_pct=np.median(err3d[m]),
                       n_eval=info.get('n_eval'), converged=info.get('converged'),
                       edges=info.get('graph',{}).get('edges'),
                       components=info.get('graph',{}).get('components'),
                       cost_drop_pct=100*(1-info['cost']/info['cost0']) if info.get('cost0') else None,
                       valid_start=info.get('valid_start'),valid_end=info.get('valid_end'))
            rows.append(row)
    with (root/'summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    keys = ['all_median','facade_entry_median','entry_tunnel_median','tunnel_median',
            'all_p90','entry_tunnel_p90','all_3d_pct','entry_tunnel_3d_pct']
    summary = {name:{k:round(float(np.median([x[k] for x in rows if x['method']==name])),5)
                     for k in keys} for name in MODES}
    (root/'median.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    print(keys)
    for name, stats in summary.items():
        print(name, *stats.values())
    print('entry pairs',np.unique(cams[m],axis=0,return_counts=True))


if __name__ == '__main__':
    main(*sys.argv[1:])
