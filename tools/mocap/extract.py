"""GEM result -> npz with SOMA world joint positions and rotations (rest, raw, contact/IK)."""
import os
import sys

import numpy as np, torch
from gem.inference.postprocess import postprocess_motion_result
from gem.motion.geometry import MotionGeometry

ASSETS = os.path.join(os.environ["GEM_DIR"], "assets/soma")
result = torch.load(sys.argv[1], weights_only=False)
geo = MotionGeometry(ASSETS, apply_correctives=False)


def fk(params):
    T = params["global_orient"].shape[1]
    values = {}
    for name in ("body_pose", "global_orient", "transl"):
        values[name] = params[name][0].float()
    for name in ("identity_coeffs", "scale_params"):
        v = params[name]
        v = v[0] if v.ndim == 3 else v.expand(T, -1)
        values[name] = v.float().reshape(T, -1).mean(0, keepdim=True).expand(T, -1)
    with torch.inference_mode():
        out = geo.body_model(**values, pose2rot=True, apply_correctives=False,
                             return_joints_only=True, repose_to_bind_pose=True)
    return out, values


raw = result["pred_soma_params_global"]
cam, _ = fk(result["pred_soma_params_incam"])
out, values = fk(raw)
rest_values = {k: v[:1].clone() for k, v in values.items()}
for k in ("body_pose", "global_orient", "transl"):
    rest_values[k].zero_()
with torch.inference_mode():
    rest = geo.body_model(**rest_values, pose2rot=True, apply_correctives=False,
                          return_joints_only=True, repose_to_bind_pose=True)
rt = geo.body_model.runtime
names = getattr(rt, "_public_joint_names", None)
if names is None:
    names = rt.rig_data["joint_names"]
save = {"names": np.array([str(n) for n in names]),
        "rest_P": rest["joints"][0].numpy(), "rest_T": rest["transforms"][0].numpy(),
        "raw_P": out["joints"].numpy(), "raw_T": out["transforms"].numpy(),
        "cam_P": cam["joints"].numpy(), "cam_T": cam["transforms"].numpy(),
        "conf": result["static_conf_logits"].numpy(),
        "boxes": np.asarray(result["tracking"]["boxes_xyxy"])}
sample_fps = result.get("video", {}).get("source", {}).get("sample_fps")
if sample_fps:  # run.py gave GEM the true pictures: they are this far apart in time
    save["sample_fps"] = np.float64(sample_fps)
try:
    post = postprocess_motion_result(result, soma_assets=ASSETS)
    o2, _ = fk(post["pred_soma_params_global"])
    save["post_P"], save["post_T"] = o2["joints"].numpy(), o2["transforms"].numpy()
except Exception as e:
    print("postprocess failed:", repr(e))
np.savez_compressed(sys.argv[2], **save)
for k, v in save.items():
    print(k, np.shape(v))
print(list(save["names"]))
