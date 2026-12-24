"""Retargeting tests on a synthetic performer and synthetic skeletons (no LFS assets needed).

python -m unittest tools.mocap.studio.tests.test_retarget
"""
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from tools.mocap.studio.from_gem import PARENT_OF
from tools.mocap.studio.motion import CONTACTS, Motion
from tools.mocap.studio.retarget import export_glb, import_glb, load_rig, retarget
from tools.mocap.studio.retarget import gltf, metrics
from tools.mocap.studio.retarget.rig import normalise

BODY = {  # name: (parent, rest position of the left side), metres
    "hips": (None, (0, 0.95, 0)), "spine": ("hips", (0, 1.1, 0)), "chest": ("spine", (0, 1.3, 0)),
    "neck": ("chest", (0, 1.5, 0)), "head": ("neck", (0, 1.62, 0)),
    "shoulder": ("chest", (0.03, 1.45, 0)), "upper_arm": ("shoulder", (0.18, 1.45, 0)),
    "forearm": ("upper_arm", (0.46, 1.45, -0.01)), "hand": ("forearm", (0.72, 1.45, 0)),
    "thigh": ("hips", (0.1, 0.92, 0)), "shin": ("thigh", (0.1, 0.5, 0.02)), "foot": ("shin", (0.1, 0.09, 0)),
    "toe": ("foot", (0.1, 0.03, 0.13)),
}
SIDED = ("shoulder", "upper_arm", "forearm", "hand", "thigh", "shin", "foot", "toe")
SOURCE = {"Hips": "hips", "Spine1": "spine", "Spine2": "spine", "Chest": "chest", "Neck1": "neck", "Neck2": "neck",
          "Head": "head", "Shoulder": "shoulder", "Arm": "upper_arm", "ForeArm": "forearm", "Hand": "hand",
          "Leg": "thigh", "Shin": "shin", "Foot": "foot", "ToeBase": "toe"}


def skeleton(path, scale=1.0, legs=1.0):
    """A small humanoid .glb; `legs` shortens or lengthens the legs relative to the rest."""
    names, parents, pos = [], [], []
    for name, (parent, at) in BODY.items():
        for side, sign in ((".L", 1), (".R", -1)) if name in SIDED else (("", 1),):
            p = np.array(at, float) * [sign, 1, 1]
            p[1] = p[1] * legs if p[1] <= 0.95 and name in ("hips", "thigh", "shin", "foot", "toe") else \
                p[1] + 0.95 * (legs - 1)
            names.append(name + side)
            up = None if parent is None else parent + (side if parent in SIDED else "")
            parents.append(-1 if up is None else names.index(up))
            pos.append(p * scale)
    nodes = []
    for j, name in enumerate(names):
        at = pos[j] - (pos[parents[j]] if parents[j] >= 0 else 0)
        nodes.append({"name": name, "translation": [float(v) for v in at]})
    for j, p in enumerate(parents):
        if p >= 0:
            nodes[p].setdefault("children", []).append(j)
    doc = {"asset": {"version": "2.0"}, "nodes": nodes, "scenes": [{"nodes": [0]}], "scene": 0,
           "skins": [{"joints": list(range(len(names)))}], "bufferViews": [], "accessors": []}
    gltf.write(str(path), doc, b"")


def performer(frames=20):
    """A capture: standing, bending the knees and swinging the arms, feet on the ground."""
    names = [n for n in PARENT_OF]
    parents = np.array([names.index(PARENT_OF[n]) if PARENT_OF[n] else -1 for n in names])
    rest = np.zeros((len(names), 3))
    for j, name in enumerate(names):
        side = -1 if name.startswith("Right") else 1
        short = name.replace("Left", "").replace("Right", "")
        if short in SOURCE:
            at = np.array(BODY[SOURCE[short]][1], float) * [side, 1, 1]
            if short in ("Spine1", "Neck1"):
                at[1] -= 0.05
        else:
            at = rest[parents[j]] + [0.02 * side, 0, 0]
            if "Index" in name:
                at[2] += 0.02
            if "Pinky" in name:
                at[2] -= 0.02
        rest[j] = at
    turns = np.tile(np.eye(3), (frames, len(names), 1, 1))
    wave = np.sin(np.linspace(0, np.pi, frames))
    for f in range(frames):
        for side, sign in (("Left", 1), ("Right", -1)):
            thigh = Rotation.from_euler("x", -40 * wave[f], degrees=True).as_matrix()
            shin = Rotation.from_euler("x", 40 * wave[f], degrees=True).as_matrix()
            arm = Rotation.from_euler("z", -60 * sign, degrees=True).as_matrix()
            fore = Rotation.from_euler("x", -70 * wave[f], degrees=True).as_matrix() @ arm
            for part, value in (("Leg", thigh), ("Shin", shin), ("Arm", arm), ("ForeArm", fore), ("Hand", fore)):
                turns[f, names.index(side + part)] = value
    pos = np.zeros((frames, len(names), 3))
    for f in range(frames):
        for j, p in enumerate(parents):
            pos[f, j] = rest[j] if p < 0 else pos[f, p] + turns[f, p] @ (rest[j] - rest[p])
        low = min(pos[f, names.index("LeftFoot"), 1], pos[f, names.index("RightFoot"), 1])
        pos[f, :, 1] -= low - 0.09
    contacts = np.zeros((frames, 4), bool)
    contacts[:, :2] = True
    rot = Rotation.from_matrix(turns.reshape(-1, 3, 3)).as_quat().reshape(frames, len(names), 4)
    return Motion(30.0, names, parents, rest, pos, rot, np.ones((frames, len(names))), contacts,
                  meta={"stage": "capture"})


class Retarget(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.src = performer()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_on(self, name, constraints=None, **build):
        path = self.dir / f"{name}.glb"
        skeleton(path, **build)
        rig = load_rig(str(path))
        take = retarget(self.src, rig, constraints, smooth=0)
        return path, rig, take

    def test_names_of_several_conventions(self):
        for name in ("DEF-upper_arm.L", "mixamorig:LeftArm", "upperarm_l", "L_UpperArm"):
            base, side = normalise(name)
            self.assertIn(base, ("upperarm", "arm"), name)
            self.assertEqual(side, "L", name)

    def test_planted_feet_and_ground_for_other_proportions(self):
        for name, build in (("tall", {"scale": 2.0}), ("stubby", {"scale": 0.5, "legs": 0.6})):
            _, rig, take = self.run_on(name, **build)
            take.validate()
            got = metrics.measure(take, rig, self.src)
            self.assertLess(got["foot_slide_cm"], 0.5 * build["scale"] + 0.1, name)
            self.assertLess(got["ground_penetration_cm"], 1.0, name)
            self.assertLess(got["limb_error_deg"], 12.0, name)
            self.assertEqual(take.meta["stage"], "rig")

    def test_elbows_and_knees_stay_hinges(self):
        _, rig, take = self.run_on("hinge")
        R = Rotation.from_quat(take.rot.reshape(-1, 4)).as_matrix().reshape(take.frames, -1, 3, 3)
        for upper, lower in (("upper_arm", "forearm"), ("thigh", "shin")):
            for side in "LR":
                a, b = rig.roles[f"{upper}.{side}"], rig.roles[f"{lower}.{side}"]
                turn = Rotation.from_matrix(R[:, a].transpose(0, 2, 1) @ R[:, b]).as_rotvec()
                spread = np.linalg.svd(turn, compute_uv=False)
                self.assertLess(spread[1], 0.35 * spread[0] + 0.05, f"{lower}.{side} leaves its plane")

    def test_grip_two_hands_and_unreachable_surface(self):
        items = [{"type": "grip", "hand": "hand_r", "point": [-0.1, 1.15, 0.28], "frames": [5, 14]},
                 {"type": "two_hands", "hand": "hand_r", "other": "hand_l", "distance": 0.2, "axis": [1, 0, 0],
                  "frames": [5, 14]},
                 {"type": "surface", "hand": "hand_l", "point": [0, -1, 0], "normal": [0, 1, 0], "frames": [17, 19],
                  "blend": 1}]
        _, _, take = self.run_on("grip", items)
        report = {(g["type"], g["hand"]): g for g in take.meta["grips"]}
        self.assertTrue(report["grip", "hand_r"]["ok"], report)
        self.assertTrue(report["two_hands", "hand_l"]["ok"], report)
        self.assertFalse(report["surface", "hand_l"]["ok"], "an unreachable target must be reported")
        self.assertTrue(take.contacts[5:15, CONTACTS.index("hand_r")].all())

    def test_export_and_import_round_trip(self):
        path, _, take = self.run_on("round")
        out = self.dir / "clip.glb"
        info = export_glb(take, str(path), str(out), "clip")
        self.assertAlmostEqual(info["duration"], (take.frames - 1) / 30, 3)
        self.assertTrue(out.with_suffix(".json").exists())
        back = import_glb(str(out))
        self.assertEqual(back.names, take.names)
        np.testing.assert_allclose(back.pos, take.pos, atol=1e-4)
        self.assertGreater(np.abs((back.rot * take.rot).sum(-1)).min(), 0.99999)

    def test_export_never_overwrites_the_skeleton(self):
        path, _, take = self.run_on("safe")
        with self.assertRaises(ValueError):
            export_glb(take, str(path), str(path))

    def test_quadruped_is_refused(self):
        path = self.dir / "quad.glb"
        nodes = [{"name": "hips"}, {"name": "head"}, {"name": "front_upper.L"}]
        gltf.write(str(path), {"asset": {"version": "2.0"}, "nodes": nodes, "skins": [{"joints": [0, 1, 2]}]}, b"")
        with self.assertRaisesRegex(ValueError, "quadruped"):
            load_rig(str(path))


if __name__ == "__main__":
    unittest.main()
