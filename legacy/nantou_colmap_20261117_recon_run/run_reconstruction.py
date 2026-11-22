import os
os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"
from pathlib import Path
import zipfile, hashlib, json, time, sqlite3, csv, traceback
import pycolmap as pc
root = Path.home()/"nantou-reconstruction-20261117"
data = Path.home()/"data"/"nantou-reconstruction-20261117"
data.mkdir(exist_ok=True)
archive = Path.home()/"data"/"nantou-reconstruction-20261117-input.zip"
assert hashlib.sha256(archive.read_bytes()).hexdigest() == "937f294d2dfb48ac9967956db52597c329c71d4e8c42c81b13bd1f1416ced41c"
images = data/"images"
images.mkdir(exist_ok=True)
with zipfile.ZipFile(archive) as z:
    for name in z.namelist():
        assert Path(name).name == name
        (images/name).write_bytes(z.read(name))
gate = ["IMG20261112134742.jpg","IMG20261112135025.jpg","IMG20261112135039.jpg","IMG_0313.JPG"]
ruins = sorted(p.name for p in images.iterdir() if p.name not in gate)
summary = {"pycolmap":pc.__version__, "device":"CPU", "threads":4, "max_image_size":1600,
           "input_sha256":hashlib.sha256(archive.read_bytes()).hexdigest(),
           "groups":{"gate":gate,"ruins":ruins}, "models":{}, "timing_seconds":{}}
def save():
    (root/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2))
db = root/"database.db"
t=time.monotonic()
ex=pc.FeatureExtractionOptions()
ex.num_threads=4; ex.use_gpu=False; ex.max_image_size=1600
ex.sift.max_num_features=8192
pc.extract_features(str(db),str(images),camera_mode=pc.CameraMode.AUTO,
                    camera_model="SIMPLE_RADIAL",extraction_options=ex,device=pc.Device.cpu)
summary["timing_seconds"]["extraction"]=time.monotonic()-t
save()
t=time.monotonic()
mt=pc.FeatureMatchingOptions(); mt.num_threads=4; mt.use_gpu=False
pc.match_exhaustive(str(db),matching_options=mt,device=pc.Device.cpu)
summary["timing_seconds"]["matching"]=time.monotonic()-t
con=sqlite3.connect(db)
names=dict(con.execute("SELECT image_id,name FROM images"))
counts=dict(con.execute("SELECT image_id,rows FROM keypoints"))
summary["keypoints"]={names[k]:v for k,v in counts.items()}
pairs=[]
for pid,n,cfg in con.execute("SELECT pair_id,rows,config FROM two_view_geometries"):
    i=pid//2147483647; j=pid%2147483647
    pairs.append({"image1":names[i],"image2":names[j],"inliers":n,"config":cfg})
pairs.sort(key=lambda r:r["inliers"],reverse=True)
with (root/"verified_pairs.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["image1","image2","inliers","config"]); w.writeheader(); w.writerows(pairs)
summary["verified_pairs"]=pairs
save()
for group, subset in [("gate",gate),("ruins",ruins)]:
    dest=root/("sparse_"+group);dest.mkdir(exist_ok=True)
    opts=pc.IncrementalPipelineOptions()
    opts.num_threads=4;opts.mapper.num_threads=4
    opts.random_seed=42;opts.min_model_size=3;opts.image_names=subset
    opts.max_runtime_seconds=120;opts.ba_use_gpu=False
    t=time.monotonic()
    try:
        models=pc.incremental_mapping(str(db),str(images),str(dest),options=opts)
        records=[]
        for idx,rec in models.items():
            d=dest/str(idx);d.mkdir(exist_ok=True)
            rec.write(str(d));rec.write_text(str(d));rec.export_PLY(str(d/"points.ply"))
            records.append({"id":idx,"registered_images":rec.num_reg_images(),
                "names":sorted(im.name for im in rec.images.values() if im.has_pose),
                "points3D":rec.num_points3D(),
                "mean_reprojection_error_pixels":rec.compute_mean_reprojection_error(),
                "mean_track_length":rec.compute_mean_track_length()})
        summary["models"][group]=records
    except Exception:
        summary["models"][group]={"error":traceback.format_exc()}
    summary["timing_seconds"]["mapping_"+group]=time.monotonic()-t
    save()
print(json.dumps(summary,ensure_ascii=False,indent=2))

