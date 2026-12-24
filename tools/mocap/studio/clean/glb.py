"""A clip of a .glb rig -> Motion (stage "rig"), for calibration and for gating game clips.

python -m tools.mocap.studio.clean.glb <file.glb> <clip> <out.npz>

The reading is the retargeter's (retarget/clip.py); here only the DEF- bones are kept and the
contacts are left empty, so the gate finds them itself.
"""
from __future__ import annotations

import sys

import numpy as np

from ..motion import Motion
from ..retarget.clip import import_glb


def load(path: str, clip: str, fps: float = 30.0) -> Motion:
    """Sample one animation; joints are the DEF- bones (or every joint when there are none)."""
    full = import_glb(path, clip, fps)
    keep = [i for i, n in enumerate(full.names) if n.startswith("DEF-")] or list(range(len(full.names)))
    parents = []
    for i in keep:
        p = int(full.parents[i])
        while p >= 0 and p not in keep:
            p = int(full.parents[p])
        parents.append(-1 if p < 0 else keep.index(p))
    take = Motion(fps, [full.names[i] for i in keep], np.array(parents), full.rest_pos[keep],
                  full.pos[:, keep], full.rot[:, keep], full.conf[:, keep],
                  np.zeros((full.frames, 4), bool), meta={"stage": "rig", "source": f"{path}:{clip}"})
    take.validate()
    return take


if __name__ == "__main__":
    load(sys.argv[1], sys.argv[2]).save(sys.argv[3])
