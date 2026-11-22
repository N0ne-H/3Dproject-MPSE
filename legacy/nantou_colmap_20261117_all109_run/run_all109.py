import os
os.environ["CUDA_VISIBLE_DEVICES"]=""
os.environ["OMP_NUM_THREADS"]="2"
os.environ["OPENBLAS_NUM_THREADS"]="2"
from pathlib import Path
import json,hashlib,zipfile,time,sqlite3,csv
import pycolmap as pc
root=Path.home()/"nantou-all109-20261117"; data=Path.home()/"data"/"nantou-all109-20261117"
archive=data/"input.zip"
assert hashlib.sha256(archive.read_bytes()).hexdigest()=="e7e98a9813e664ba126a4c54a79ee1628897a35aa35863d1d9bfe54d51cf9b9f"
images=data/"images";images.mkdir(exist_ok=True)
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==109
    for n in z.namelist():
        assert Path(n).name==n
        (images/n).write_bytes(z.read(n))
gate=["IMG20261112134742.jpg","IMG20261112135025.jpg","IMG20261112135039.jpg","IMG_0313.JPG"]
ruins=["IMG20261112134755.jpg","IMG20261112134758.jpg","IMG20261112134810.jpg","IMG20261112134822.jpg","IMG20261112134830.jpg","IMG20261112134938.jpg","IMG20261112134942.jpg","IMG20261112134951.jpg"]
s={"count":109,"device":"CPU","threads":2,"image_max_side":1600,"sift_max_features":4096,"camera_mode":"PER_IMAGE","timings":{},"models":{}}
def save(): (root/"summary.json").write_text(json.dumps(s,indent=2))
db=root/"database.db"
e=pc.FeatureExtractionOptions();e.num_threads=2;e.use_gpu=False;e.max_image_size=1600;e.sift.max_num_features=4096
t=time.monotonic();pc.extract_features(str(db),str(images),camera_mode=pc.CameraMode.PER_IMAGE,extraction_options=e,device=pc.Device.cpu);s["timings"]["extraction"]=time.monotonic()-t;save()
m=pc.FeatureMatchingOptions();m.num_threads=2;m.use_gpu=False
t=time.monotonic();pc.match_exhaustive(str(db),matching_options=m,device=pc.Device.cpu);s["timings"]["matching"]=time.monotonic()-t
con=sqlite3.connect(db);names=dict(con.execute("SELECT image_id,name FROM images"))
pairs=[]
for pid,n,cfg in con.execute("SELECT pair_id,rows,config FROM two_view_geometries"):
    pairs.append({"image1":names[pid//2147483647],"image2":names[pid%2147483647],"inliers":n,"config":cfg})
pairs.sort(key=lambda x:x["inliers"],reverse=True)
with (root/"all_pairs.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["image1","image2","inliers","config"]);w.writeheader();w.writerows(pairs)
def comp(seed,threshold):
    seen={seed};changed=True
    while changed:
        changed=False
        for p in pairs:
            if p["inliers"]>=threshold and ((p["image1"] in seen)!=(p["image2"] in seen)):
                seen.update([p["image1"],p["image2"]]);changed=True
    return sorted(seen)
s["gate_new_connections"]=[p for p in pairs if p["inliers"]>0 and ((p["image1"] in gate)!=(p["image2"] in gate))]
s["gate_internal_pairs"]=[p for p in pairs if p["image1"] in gate and p["image2"] in gate]
s["front_component_min30"]=comp(gate[0],30);s["front_component_min50"]=comp(gate[0],50)
s["all_nonzero_pair_count"]=sum(p["inliers"]>0 for p in pairs)
save()
connected=sorted(set(gate).union(*(set(comp(g,30)) for g in gate)))
s["gate_mapping_inputs"]=connected
for group,subset in [("gate_expanded",connected),("ruins_expanded",ruins)]:
    dest=root/group;dest.mkdir(exist_ok=True)
    o=pc.IncrementalPipelineOptions();o.num_threads=2;o.mapper.num_threads=2;o.image_names=subset;o.min_model_size=2;o.random_seed=42;o.mapper.init_min_tri_angle=4;o.max_runtime_seconds=120
    t=time.monotonic();models=pc.incremental_mapping(str(db),str(images),str(dest),options=o)
    rr=[]
    for idx,r in models.items():
        p=dest/str(idx);p.mkdir(exist_ok=True);r.write(str(p));r.write_text(str(p));r.export_PLY(str(p/"points.ply"))
        rr.append({"id":idx,"registered_images":r.num_reg_images(),"names":sorted(im.name for im in r.images.values() if im.has_pose),"points3D":r.num_points3D(),"mean_reprojection_error_pixels":r.compute_mean_reprojection_error(),"mean_track_length":r.compute_mean_track_length()})
    s["models"][group]=rr;s["timings"]["mapping_"+group]=time.monotonic()-t;save()
print(json.dumps(s,indent=2))

