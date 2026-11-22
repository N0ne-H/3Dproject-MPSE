import os
os.environ["CUDA_VISIBLE_DEVICES"]=""
os.environ["OMP_NUM_THREADS"]="4"
os.environ["OPENBLAS_NUM_THREADS"]="4"
import pycolmap as pc,json,time
from pathlib import Path
root=Path.home()/"nantou-reconstruction-20261117"
base=json.loads((root/"summary.json").read_text())
out={"purpose":"diagnostic retry with smaller initialization triangulation angle; two-image models retained",
"init_min_tri_angle_degrees":4,"min_model_size":2,"groups":{}}
for group,names in base["groups"].items():
    d=root/("diagnostic_"+group);d.mkdir(exist_ok=True)
    o=pc.IncrementalPipelineOptions()
    o.num_threads=4;o.mapper.num_threads=4;o.random_seed=42;o.image_names=names
    o.min_model_size=2;o.mapper.init_min_tri_angle=4;o.max_runtime_seconds=120
    t=time.monotonic()
    models=pc.incremental_mapping(str(root/"database.db"),str(Path.home()/"data"/"nantou-reconstruction-20261117"/"images"),str(d),options=o)
    rr=[]
    for idx,r in models.items():
        p=d/str(idx);p.mkdir(exist_ok=True);r.write(str(p));r.write_text(str(p));r.export_PLY(str(p/"points.ply"))
        rr.append({"id":idx,"registered_images":r.num_reg_images(),"names":sorted(im.name for im in r.images.values() if im.has_pose),"points3D":r.num_points3D(),"mean_reprojection_error_pixels":r.compute_mean_reprojection_error(),"mean_track_length":r.compute_mean_track_length()})
    out["groups"][group]={"models":rr,"seconds":time.monotonic()-t}
(root/"diagnostic_summary.json").write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))

