"""Score gate100 runs on held-out COLMAP tracks and 100-view clouds.

Inputs: ``runs/gate100/runs/*.{json,npy}``, ``GATE100_INPUT/colmap_tracks.bin``,
``GATE100_INPUT/gate100_colmap_points.ply``, and COLMAP reference poses.
Outputs: ``runs/gate100/metrics.csv``, ``evaluation_observations.npy``,
``errors/*.npy``, and ``*_native_only.json``.
Note: module helpers ``cloud_stats`` and ``score`` rely on globals (``ref``,
``tree``, ``obs``, ``gt``) initialized under ``if __name__ == '__main__'``.
"""
from run100 import *
from track2 import eval_pose,run_l1
import csv,struct
from scipy.spatial import cKDTree
from functools import lru_cache

def tracks():
    features={}
    f=SRC/'colmap_tracks.bin'
    assert digest(f)=='bc41b44d850f08db39ec9fede3a0852e6df68bc9a784f2f42c9cf1e8989d8b51'
    with f.open('rb') as stream:
        def count():
            return struct.unpack('<Q',stream.read(8))[0]
        assert count()==100
        for _ in range(100):
            stream.read(64)
            name=bytearray()
            while (v:=stream.read(1))!=b'\0':
                assert v and len(name)<200
                name+=v
            i=int(Path(name.decode()).stem)
            a=np.fromfile(stream,dtype=[('uv','<f8',2),('id','<i8')],count=count())
            a=a[a['id']>=0]
            features[i]=a
    assert sorted(features)==list(range(100))
    pieces=[]
    train=set().union(*[set(run_l3.select_pairs(100,10,120,m)) for m in [False,True]])
    for k in (3,5,7,9,11):
        for i in range(100-k):
            j=i+k
            assert (i,j) not in train
            a,b=features[i],features[j]
            common,u,v=np.intersect1d(a['id'],b['id'],return_indices=True)
            if len(common)<20: continue
            idx=np.linspace(0,len(common)-1,min(len(common),100)).astype(int)
            data=np.c_[a['uv'][u[idx]],b['uv'][v[idx]]]
            inside=((data>3)&(data<[537,957,537,957])).all(1)
            if inside.sum()>=20:
                pieces.append(np.c_[np.tile([i,j],(inside.sum(),1)),data[inside],common[idx][inside]])
    return np.vstack(pieces)

def prep_xy(x,K,D):
    wh=np.array(D.shape[1:][::-1])
    coords=x[:,2:6].reshape(-1,2,2)
    directions=[]
    for side in [0,1]:
        i,j=x[:,side].astype(int),x[:,1-side].astype(int)
        uv=coords[:,side]*wh/[540,960]-.5
        depth=np.empty(len(i))
        for t in np.unique(i):
            sel=i==t
            depth[sel]=run_l3._bilinear(D[t],*uv[sel].T)
        assert (np.isfinite(depth)&(depth>0)).all()
        rays=np.linalg.solve(K[i],np.c_[uv,np.ones(len(i))][...,None])
        directions.append((i,j,rays*depth[:,None,None],coords[:,1-side],wh))
    return directions

def reproj(P,K,dirs):
    errors=[]
    for i,j,X,ref,wh in dirs:
        Xw=P[i,:3,:3]@X+P[i,:3,3:]
        cam=P[j,:3,:3].transpose(0,2,1)@(Xw-P[j,:3,3:])
        uv=(K[j]@cam)[...,0]
        xy=(uv[:,:2]/np.maximum(uv[:,2:],1e-9)+.5)*[540,960]/wh
        errors.append(np.where(uv[:,2]>0,np.linalg.norm(xy-ref,axis=1),np.hypot(540,960)))
    return np.mean(errors,axis=0)

def samples(K,pts,D,C):
    # Full 100-view support. Same 50x50 grid per view and frozen confidence mask.
    h,w=D.shape[1:]
    y,x=np.meshgrid(np.linspace(0,h-1,50,dtype=int),np.linspace(0,w-1,50,dtype=int),indexing='ij')
    i,y,x=np.broadcast_arrays(np.arange(100)[:,None,None],y,x)
    d,c=D[i,y,x],C[i,y,x]
    valid=np.isfinite(d)&(d>0)&np.isfinite(c)&np.isfinite(pts[i,y,x]).all(3)
    mask=valid&(c>=np.nanpercentile(np.where(valid,c,np.nan),25,axis=(1,2),keepdims=True))
    return i[mask],y[mask],x[mask]

def cloud_stats(X,T):
    # Depends on module global `ref` set under `__main__`.
    d=cKDTree(X).query(ref)[0]
    rev=T.query(X)[0]
    return dict(nn50=np.median(d),nn90=np.percentile(d,90),reverse50=np.median(rev),
                reverse90=np.percentile(rev,90),cloud_n=len(X))

def save(rows,path):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def score(b):
    P,K,pts,D,C=load(b)
    mask=samples(K,pts,D,C)
    dirs=prep_xy(obs,K,D)
    rows=[]
    for method,seed in [('none',-1)]+[(m,s) for s in range(3) for m in MODES]:
        tag=f'{b}__{method}__{seed}'
        if method=='none':
            Q=P
            info={}
            timing=0
        else:
            f=OUT/(tag+'.json')
            if not f.exists(): continue
            r=json.loads(f.read_text())
            Q=np.load(f.with_suffix('.npy'))
            info=r['info']
            timing=r['seconds']
        ev=eval_pose.evaluate(Q,gt,align='sim3')
        _,sim=eval_pose.align_paths(Q,gt,'sim3')
        transform=lambda xyz: sim['s']*(xyz@sim['R'].T)+sim['t']
        if method=='none':
            native=cloud_stats(transform(pts[mask]),tree)
            (ROOT/(b+'_native_only.json')).write_text(json.dumps(native,indent=2))
        lifted=run_l1.pose_only_cloud(D,K,Q)[mask]
        cloud=cloud_stats(transform(lifted),tree)
        err=reproj(Q,K,dirs)
        np.save(ROOT/'errors'/(tag+'.npy'),err)
        row=dict(base=b,method=method,seed=seed,**{k:ev[k] for k in ('ate','auc5','auc15','auc30','rpe_t','rpe_r')},
                 px50=np.median(err),px90=np.percentile(err,90),**cloud,
                 **{k:info.get('graph',{}).get(k) for k in ('components','edges','isolated')},
                 **{k:info.get(k) for k in ('valid_start','valid_end','cost0','cost','converged','n_eval')},
                 seconds=timing)
        rows.append(row)
    return rows

if __name__=='__main__':
    gt=np.load(SRC/'colmap/gate100.npy')
    with (SRC/'gate100_colmap_points.ply').open('rb') as f:
        header=f.read(512).split(b'end_header\n')[0]+b'end_header\n'
        f.seek(len(header))
        ref=np.fromfile(f,dtype=[('xyz','<f4',3),('rgb','u1',3)])['xyz'].astype(float)
    assert len(ref)==45459
    tree=cKDTree(ref)
    obs=tracks()
    print('matches',len(obs),'pairs',len(np.unique(obs[:,:2],axis=0)),'tracks',len(np.unique(obs[:,6])),flush=True)
    np.save(ROOT/'evaluation_observations.npy',obs)
    (ROOT/'errors').mkdir(exist_ok=True)
    rows=[]
    for b in BACKBONES:
        rows.extend(score(b))
        print(b,len(rows),flush=True)
    save(rows,ROOT/'metrics.csv')
