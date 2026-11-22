import os
os.environ["CUDA_VISIBLE_DEVICES"]=""
os.environ["OMP_NUM_THREADS"]="2"
os.environ["OPENBLAS_NUM_THREADS"]="2"
from pathlib import Path
import pycolmap as pc,time,json
root=Path.home()/"nantou-all109-20261117"
images=Path.home()/"data"/"nantou-reconstruction-20261117"/"images"
gate=["IMG20261112134742.jpg","IMG20261112135025.jpg","IMG20261112135039.jpg","IMG_0313.JPG"]
db=root/"gate_highres.db"
summary={"input":"4 original gate photos; no resized screening files","max_image_size":2400,"camera_mode":"PER_IMAGE","affine_shape":True,"domain_size_pooling":True,"matching":"guided CPU","timings":{},"models":{}}
e=pc.FeatureExtractionOptions();e.num_threads=2;e.max_image_size=2400;e.use_gpu=False
e.sift.max_num_features=8192;e.sift.estimate_affine_shape=True;e.sift.domain_size_pooling=True
t=time.monotonic();pc.extract_features(str(db),str(images),image_names=gate,camera_mode=pc.CameraMode.PER_IMAGE,extraction_options=e,device=pc.Device.cpu);summary["timings"]["extraction"]=time.monotonic()-t
m=pc.FeatureMatchingOptions();m.num_threads=2;m.use_gpu=False;m.guided_matching=True
t=time.monotonic();pc.match_exhaustive(str(db),matching_options=m,device=pc.Device.cpu);summary["timings"]["matching"]=time.monotonic()-t
for tag,relaxed in [("normal",False),("relaxed",True)]:
 d=root/("gate_highres_"+tag);d.mkdir(exist_ok=True)
 o=pc.IncrementalPipelineOptions();o.num_threads=2;o.mapper.num_threads=2;o.image_names=gate;o.min_model_size=2;o.random_seed=42;o.max_runtime_seconds=120
 if relaxed:
  o.mapper.init_min_num_inliers=30;o.mapper.init_min_tri_angle=2;o.mapper.init_max_error=8;o.mapper.abs_pose_min_inlier_ratio=.15;o.mapper.abs_pose_min_num_inliers=20
 t=time.monotonic();rr=pc.incremental_mapping(str(db),str(images),str(d),options=o)
 result=[]
 for idx,r in rr.items():
  p=d/str(idx);p.mkdir(exist_ok=True);r.write(str(p));r.write_text(str(p));r.export_PLY(str(p/"points.ply"))
  result.append({"id":idx,"registered_images":r.num_reg_images(),"names":sorted(im.name for im in r.images.values() if im.has_pose),"points3D":r.num_points3D(),"mean_reprojection_error_pixels":r.compute_mean_reprojection_error(),"mean_track_length":r.compute_mean_track_length()})
 summary["models"][tag]=result;summary["timings"]["mapping_"+tag]=time.monotonic()-t
 (root/"highres_summary.json").write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))

