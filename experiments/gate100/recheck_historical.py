"""Three-way historical cloud control (A native / B orig depth / C BA depth).

Inputs: ``GATE100_INPUT`` (reference poses, PLY cloud, frozen arrays) and
historical hard-gated poses under ``predictions/*_gated_p3d/nantou/gate100.npy``.
Outputs: ``runs/gate100/historical_abc.csv``.
Uses the legacy 14/12-view sampler; not directly comparable to 100-view NN stats.
"""
from run100 import *
from track2 import run_l1,eval_pose
from scipy.spatial import cKDTree
from score100 import save
gt=np.load(SRC/'colmap/gate100.npy')
with (SRC/'gate100_colmap_points.ply').open('rb') as f:
    hdr=f.read(512).split(b'end_header\n')[0]+b'end_header\n'
    f.seek(len(hdr))
    ref=np.fromfile(f,dtype=[('xyz','<f4',3),('rgb','u1',3)])['xyz'].astype(float)
rows=[]
for b in BACKBONES:
    P,K,X,D,C=load(b)
    n,h,w=D.shape
    nf=max(1,int(np.sqrt(300000/(n*h*w))*n))
    idx=np.linspace(0,n-1,nf).astype(int)
    step=max(1,int(np.sqrt(h*w/(300000//nf))))
    prev=np.load('predictions/'+b+'_gated_p3d/nantou/gate100.npy')
    for name,Q in [('A_native',P),('B_orig_depth',P),('C_historical_ba_depth',prev)]:
        W=X[idx] if name=='A_native' else run_l1.pose_only_cloud(D[idx],K[idx],Q[idx])
        part=[]
        for j,i in enumerate(idx):
            x=W[j,::step,::step].reshape(-1,3)
            c=C[i,::step,::step].reshape(-1)
            ok=np.isfinite(x).all(1)&np.isfinite(c)
            part.append(x[ok&(c>=np.percentile(c[ok],25))])
        R,t,s=eval_pose.umeyama(Q[:,:3,3],gt[:,:3,3],True)
        z=s*np.concatenate(part)@R.T+t
        distance=cKDTree(z).query(ref)[0]
        rows.append(dict(model=b,source=name,views=nf,count=len(z),median=np.median(distance),p90=np.percentile(distance,90)))
        print(b,name,nf,len(z),round(np.median(distance),6))
save(rows,ROOT/'historical_abc.csv')
