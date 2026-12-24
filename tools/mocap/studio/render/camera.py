"""Fixed pinhole camera fitted to the video's 2D points, and the fallback orbit views.

Space: Blender (Z up, the character faces -Y). Azimuth 0 = in front, 90 = on the character's left.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import least_squares

VIEWS = {"front": 0, "left": 90, "back": 180, "right": -90, "threequarter": 40, "side": -90}

# 2D reader joint -> game rig bone whose head sits on the same spot
PAIRS = {"Head": "DEF-head", "LeftArm": "DEF-upper_arm.L", "RightArm": "DEF-upper_arm.R",
         "LeftForeArm": "DEF-forearm.L", "RightForeArm": "DEF-forearm.R", "LeftHand": "DEF-hand.L",
         "RightHand": "DEF-hand.R", "LeftLeg": "DEF-thigh.L", "RightLeg": "DEF-thigh.R",
         "LeftShin": "DEF-shin.L", "RightShin": "DEF-shin.R", "LeftFoot": "DEF-foot.L",
         "RightFoot": "DEF-foot.R"}


def basis(yaw: float, pitch: float) -> np.ndarray:
    """Rows: camera right, up, forward in world space."""
    f = np.array([math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)])
    r = np.cross(f, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    return np.stack([r, np.cross(r, f), f])


def project(params, points: np.ndarray, size) -> np.ndarray:
    """Pixels of world points [N,3]; params = x, y, z, yaw, pitch, focal px."""
    cam = (points - params[:3]) @ basis(params[3], params[4]).T
    z = np.maximum(cam[:, 2], 0.1)
    return np.stack([size[0] / 2 + params[5] * cam[:, 0] / z, size[1] / 2 - params[5] * cam[:, 1] / z], 1)


def fit(points: np.ndarray, pixels: np.ndarray, weight: np.ndarray, size) -> tuple[np.ndarray, float]:
    """(params, median error px) of the still camera that best draws points [N,3] on pixels [N,2]."""
    keep = weight > 0.5
    points, pixels = points[keep], pixels[keep]
    centre = points.mean(0)
    best = None
    for azimuth in range(0, 360, 45):
        away = np.array([math.cos(math.radians(azimuth)), math.sin(math.radians(azimuth)), 0])
        start = [*(centre + 6 * away), math.radians(azimuth + 180), 0.0, 1.3 * size[0]]
        sol = least_squares(lambda p: (project(p, points, size) - pixels).ravel(), start, loss="soft_l1",
                            f_scale=12, x_scale=[1, 1, 1, .3, .1, 200], max_nfev=200,
                            bounds=([-40, -40, -1, -7, -.8, .7 * size[0]], [40, 40, 6, 14, .8, 3 * size[0]]))
        if best is None or sol.cost < best.cost:
            best = sol
    err = np.linalg.norm(project(best.x, points, size) - pixels, axis=1)
    return best.x, float(np.median(err))
