"""Synthetic proofs of each fix of the cleanup and of each verdict of the gate.

python -m pytest tools/mocap/studio/tests/test_clean.py   (or python -m unittest ...)
"""
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from tools.mocap.studio.motion import Motion
from tools.mocap.studio.clean import feet, filters, gate, grips, rig
from tools.mocap.studio.clean.pipeline import Options, clean

FPS = 30
# name, parent, rest position (left is +X)
BONES = [("Hips", None, (0, 0.95, 0)), ("Chest", "Hips", (0, 1.25, 0)), ("Neck1", "Chest", (0, 1.45, 0)),
         ("Head", "Neck1", (0, 1.58, 0))]
for _side, _x in (("Left", 1), ("Right", -1)):
    BONES += [(f"{_side}Arm", "Chest", (0.18 * _x, 1.40, 0)), (f"{_side}ForeArm", f"{_side}Arm", (0.46 * _x, 1.40, 0)),
              (f"{_side}Hand", f"{_side}ForeArm", (0.72 * _x, 1.40, 0)),
              (f"{_side}HandMiddle1", f"{_side}Hand", (0.80 * _x, 1.40, 0)),
              (f"{_side}Leg", "Hips", (0.10 * _x, 0.90, 0)), (f"{_side}Shin", f"{_side}Leg", (0.10 * _x, 0.48, 0)),
              (f"{_side}Foot", f"{_side}Shin", (0.10 * _x, 0.07, 0)),
              (f"{_side}ToeBase", f"{_side}Foot", (0.10 * _x, 0.016, 0.13)),
              (f"{_side}ToeEnd", f"{_side}ToeBase", (0.10 * _x, 0.0, 0.19))]
NAMES = [b[0] for b in BONES]
PARENTS = np.array([NAMES.index(p) if p else -1 for _, p, _ in BONES])
REST = np.array([b[2] for b in BONES], float)


def make(frames=60, crouch=0.03, **rotations):
    """A character standing with bent knees; rotations: joint name -> [T,3] rotvec degrees (local)."""
    T = frames
    Q = np.tile([0.0, 0, 0, 1], (T, len(NAMES), 1))
    bend = np.arccos(1 - crouch / 0.82)
    for side in ("Left", "Right"):
        for joint, angle in (("Leg", -bend), ("Shin", 2 * bend), ("Foot", -bend)):
            Q[:, NAMES.index(side + joint)] = Rotation.from_euler("x", angle).as_quat()
    for name, vec in rotations.items():
        j = NAMES.index(name)
        Q[:, j] = (Rotation.from_quat(Q[:, j]) * Rotation.from_rotvec(np.radians(vec))).as_quat()
    off = np.zeros((T, len(NAMES), 3))
    for j, p in enumerate(PARENTS):
        off[:, j] = REST[j] - REST[p] if p >= 0 else REST[j] - [0, crouch, 0]
    return Q, off


def motion(Q, off, **kw):
    D, pos = rig.fk(PARENTS, Q, off)
    T = len(Q)
    return Motion(FPS, NAMES, PARENTS, REST, pos, rig.quats(D), kw.pop("conf", np.ones((T, len(NAMES)))),
                  np.zeros((T, 4), bool), **kw)


def wave(frames, degrees, period=40.0, axis=2):
    out = np.zeros((frames, 3))
    out[:, axis] = degrees * np.sin(2 * np.pi * np.arange(frames) / period)
    return out


def local(take, name):
    return rig.to_local(take)[0][:, NAMES.index(name)]


class Cleanup(unittest.TestCase):
    def test_clean_take_stays_faithful(self):
        take = motion(*make(60, LeftArm=wave(60, 40), Chest=wave(60, 8, axis=1)))
        out = clean(take)
        self.assertLess(np.linalg.norm(out.pos - take.pos, axis=2).max(), 0.012)
        self.assertLess(rig.angle_between(rig.to_local(out)[0], rig.to_local(take)[0]).max(), 2.0)

    def test_injected_foot_slide_is_removed(self):
        Q, off = make(40, crouch=0.08)
        off[:, 0, 0] += np.linspace(0, 0.12, 40)  # the whole body creeps sideways: both feet slide
        take = motion(Q, off)
        take.contacts[:, :2] = True
        self.assertEqual(gate.run(take)["items"]["1_feet_still"]["status"], "fail")
        out = clean(take, Options(balance=False))
        result = gate.run(out)["items"]["1_feet_still"]
        self.assertEqual(result["status"], "pass", result)
        self.assertLess(result["value"], 0.5)

    def test_sinking_foot_is_raised(self):
        Q, off = make(40, crouch=0.08)
        off[15:25, 0, 1] -= 0.04
        take = motion(Q, off)
        self.assertEqual(gate.run(take)["items"]["2_ground"]["status"], "fail")
        out = clean(take, Options(ground=False))
        self.assertEqual(gate.run(out)["items"]["2_ground"]["status"], "pass")

    def test_spike_is_removed(self):
        arm = wave(60, 20)
        clean_take = motion(*make(60, LeftArm=arm))
        arm = arm.copy()
        arm[30] += [0, 70, 0]
        take = motion(*make(60, LeftArm=arm))
        self.assertEqual(gate.run(take)["items"]["3_pops"]["status"], "fail")
        out = clean(take)
        self.assertEqual(out.meta["clean"]["spikes"], 1)
        self.assertLess(rig.angle_between(local(out, "LeftArm"), local(clean_take, "LeftArm")).max(), 3.0)

    def test_jitter_is_reduced_and_impact_kept(self):
        rng = np.random.default_rng(3)
        base = wave(90, 15)
        base[45:, 0] += 35  # a hit: 35 degrees in one frame
        noisy = base + rng.normal(0, 1.2, base.shape)
        ideal, take = motion(*make(90, LeftArm=base)), motion(*make(90, LeftArm=noisy))
        out = clean(take)
        before = rig.angle_between(local(take, "LeftArm"), local(ideal, "LeftArm"))
        after = rig.angle_between(local(out, "LeftArm"), local(ideal, "LeftArm"))
        quiet = np.r_[5:40, 52:85]
        self.assertLess(after[quiet].mean(), 0.65 * before[quiet].mean())
        step = rig.angle_between(local(out, "LeftArm")[45], local(out, "LeftArm")[44])
        self.assertGreater(step, 30.0)

    def test_low_confidence_span_is_filled_and_declared(self):
        arm = wave(60, 30)
        ideal = motion(*make(60, LeftArm=arm))
        bad = arm.copy()
        bad[20:30] = np.random.default_rng(0).normal(0, 40, (10, 3))
        conf = np.ones((60, len(NAMES)))
        conf[20:30, NAMES.index("LeftArm")] = 0.1
        out = clean(motion(*make(60, LeftArm=bad), conf=conf))
        self.assertIn(["LeftArm", 20, 29], out.meta["clean"]["filled"])
        self.assertLess(rig.angle_between(local(out, "LeftArm"), local(ideal, "LeftArm"))[20:30].max(), 6.0)
        self.assertLess(out.conf[25, NAMES.index("LeftArm")], 0.5)
        self.assertEqual(gate.run(out)["items"]["10_honesty"]["status"], "pass")

    def test_joint_limit(self):
        elbow = np.zeros((30, 3))
        elbow[:, 1] = 25  # +Y turns the left forearm backwards (-Z)
        take = motion(*make(30, LeftForeArm=elbow))
        self.assertEqual(gate.run(take)["items"]["5_joints"]["status"], "fail")
        self.assertNotEqual(gate.run(clean(take))["items"]["5_joints"]["status"], "fail")

    def test_straight_knee_is_never_bent_backwards(self):
        Q, off = make(30, crouch=0.0001)
        off[:, 0, 2] += np.linspace(0, 0.06, 30)
        take = motion(Q, off)
        take.contacts[:, :2] = True
        out = clean(take, Options(balance=False))
        for side in "lr":
            flex, _ = filters.hinge_angles(rig.to_local(out)[0], REST, rig.Roles(out), side, "knee")
            self.assertGreater(flex.min(), -2.0)

    def test_loop_is_closed(self):
        arm = wave(41, 25)
        arm[:, 0] = np.linspace(0, 12, 41)  # drifts: the end does not meet the start
        out = clean(motion(*make(41, LeftArm=arm)), Options(loop=True))
        self.assertLess(rig.angle_between(local(out, "LeftArm")[0], local(out, "LeftArm")[-1]), 0.1)
        self.assertEqual(out.frames, 41)

    def test_time_warp(self):
        arm = np.zeros((60, 3))
        arm[:, 2] = 60 * np.exp(-((np.arange(60) - 30) / 6.0) ** 2)
        take = motion(*make(60, LeftArm=arm))
        out = clean(take, Options(keys=((30, 20),)))
        angle = rig.angle_between(local(out, "LeftArm"), np.array([0, 0, 0, 1.0]))
        self.assertLessEqual(abs(int(angle.argmax()) - 20), 1)
        good = gate.run(out, source=take, keys=[(30, 20)])["items"]["7_timing"]
        bad = gate.run(take, source=take, keys=[(30, 24)])["items"]["7_timing"]
        self.assertEqual((good["status"], bad["status"]), ("pass", "fail"))

    def test_balance_of_a_still_pose(self):
        lean, back = np.zeros((40, 3)), np.zeros((40, 3))
        lean[:, 0], back[:, 0] = 70, 10  # bent forward with the feet left behind, standing still
        Q, off = make(40, crouch=0.08, Hips=lean, LeftLeg=back - lean, RightLeg=back - lean,
                      LeftFoot=-back, RightFoot=-back)
        off[:, 0, 1] -= 0.012  # feet back on the ground
        take = motion(Q, off)
        take.contacts[:, :2] = True
        roles = rig.Roles(take)

        def outside(m):
            com = feet.center_of_mass(m.pos, roles)[20]
            sole = np.concatenate([rig.sole_positions(rig.matrices(m.rot), m.pos, rig.soles(m, roles, s))[20]
                                   for s in "lr"])[:, [0, 2]]
            return feet.outside_support(com[[0, 2]], sole)[0]

        self.assertGreater(outside(take), 0.10)
        take.contacts[:, :2] = True
        self.assertEqual(gate.run(take)["items"]["8_weight"]["status"], "fail")
        self.assertLess(outside(clean(take)), outside(take) - 0.02)


def slide_take(frames=40, speed=0.3, brake=False):
    """Both feet down while the whole body travels forward: a skid, or the slide of a bad capture."""
    Q, off = make(frames, crouch=0.08)
    v = speed * (np.linspace(1, 0, frames) if brake else np.ones(frames))
    off[:, 0, 2] += np.cumsum(v) / FPS
    take = motion(Q, off)
    take.contacts[:, :2] = True
    return take


def travelled(take):
    return float(np.ptp(take.pos[:, NAMES.index("LeftFoot"), 2]))


class Skids(unittest.TestCase):
    def test_undeclared_drift_is_locked_and_a_declared_skid_is_kept(self):
        take = slide_take()  # 0.3 m/s at constant speed: nothing says it is on purpose
        locked = clean(take, Options(balance=False))
        self.assertLess(travelled(locked), 0.3 * travelled(take))  # as far as the legs reach
        self.assertNotIn("skids", locked.meta)
        declared = (dict(foot="l", frames=[0, 39]), dict(foot="r", frames=[0, 39]))
        kept = clean(take, Options(balance=False, skids=declared))
        self.assertAlmostEqual(travelled(kept), travelled(take), delta=0.02)
        self.assertEqual([e["source"] for e in kept.meta["skids"]], ["declared", "declared"])
        kept.contacts[:, :2] = True
        self.assertEqual(gate.run(kept)["items"]["1_feet_still"]["status"], "not-measurable")
        self.assertNotEqual(gate.run(kept)["verdict"], "FAIL")

    def test_partly_declared_skid_still_judges_the_planted_part(self):
        take = slide_take()
        take.meta["skids"] = [dict(foot=f, frames=[0, 19], source="declared") for f in "lr"]
        item = gate.run(take)["items"]["1_feet_still"]
        self.assertEqual(item["status"], "fail")  # frames 20-39 drift and were not declared
        self.assertAlmostEqual(item["value"], 19, delta=1)
        self.assertIn("skids left out", item["detail"])

    def test_braking_skid_is_found(self):
        take = slide_take(speed=0.85, brake=True)
        out = clean(take, Options(balance=False))
        self.assertEqual({e["source"] for e in out.meta["skids"]}, {"auto"})
        self.assertGreater(travelled(out), 0.8 * travelled(take))
        off = clean(take, Options(balance=False, auto_skid=False))
        self.assertLess(travelled(off), 0.6 * travelled(take))
        self.assertNotIn("skids", off.meta)


class Grips(unittest.TestCase):
    def test_grip_is_re_satisfied_after_cleanup(self):
        arm = np.tile([0.0, 40.0, 0], (40, 1))  # elbow bent forward
        arm[:, 1] *= -1
        take = motion(*make(40, crouch=0.08, RightForeArm=-arm, RightArm=wave(40, 6)))
        roles = rig.Roles(take)
        goal = grips.palm(take.pos, roles, "r") + [0.0, -0.04, 0.0]
        take.meta["grips"] = {"r": goal.tolist()}
        self.assertEqual(gate.run(take)["items"]["9_grip"]["status"], "fail")
        out = clean(take)
        self.assertEqual(gate.run(out)["items"]["9_grip"]["status"], "pass", out.meta["clean"])
        self.assertEqual(out.meta["grips"], take.meta["grips"])

    def test_targets_are_judged_only_on_the_reported_frames(self):
        take = motion(*make(40, RightArm=wave(40, 20)))
        points = grips.palm(take.pos, rig.Roles(take), "r")
        points[:10] += 0.2  # not held there: whatever is written does not count
        take.meta.update(grips={"r": points.tolist()}, grip_report=[
            {"type": "grip", "hand": "hand_r", "frames": [10, 39], "palm_error_cm_max": 0.0, "ok": True}])
        self.assertEqual(gate.run(take)["items"]["9_grip"]["status"], "pass")
        out = clean(take, Options(keys=((20, 15),)))
        self.assertEqual(len(out.meta["grips"]["r"]), out.frames)
        self.assertEqual(out.meta["grip_report"][0]["frames"], [7, out.frames - 1])
        self.assertEqual(gate.run(out)["items"]["9_grip"]["status"], "pass")

    def test_retarget_report_is_measured_against_the_source(self):
        take = motion(*make(40, RightArm=wave(40, 20)))
        take.meta["grips"] = [{"type": "grip", "hand": "hand_r", "frames": [10, 30], "palm_error_cm_max": 0.0,
                               "ok": True}]
        self.assertEqual(gate.run(take)["items"]["9_grip"]["status"], "not-measurable")
        out = clean(take, Options(keys=((20, 15),)))
        self.assertEqual(out.meta["grips"][0]["frames"], [7, 24])
        self.assertEqual(gate.run(out)["items"]["9_grip"]["status"], "pass")
        moved = motion(*make(40, RightArm=wave(40, 40)))
        moved.meta = dict(take.meta)
        self.assertEqual(gate.run(moved, source=take)["items"]["9_grip"]["status"], "fail")
        take.meta["grips"][0].update(ok=False, palm_error_cm_max=7.0)
        self.assertEqual(gate.run(take)["items"]["9_grip"]["status"], "fail")


class FootRoll(unittest.TestCase):
    def test_heel_strike_then_flat_is_not_flattened(self):
        Q, off = make(40, crouch=0.08)
        pitch = np.zeros(40)
        pitch[:12], pitch[12:15] = -18, [-12, -6, -1]  # toes up, then down flat in three frames
        for side in ("Left", "Right"):
            j = NAMES.index(side + "Foot")
            Q[:, j] = (Rotation.from_quat(Q[:, j]) * Rotation.from_euler("x", pitch[:, None], degrees=True)).as_quat()
        take = motion(Q, off)
        out = clean(take, Options(balance=False))
        foot = NAMES.index("LeftFoot")
        self.assertLess(rig.angle_between(out.rot[:, foot], take.rot[:, foot]).max(), 2.5)


class Audit(unittest.TestCase):
    SKELETON = gate.REPO / "assets/art/3d/characters/wren/char_wren_blade_combat.glb"

    def test_full_joint_audit_on_a_take(self):
        if not self.SKELETON.exists() or self.SKELETON.stat().st_size < 1000:
            self.skipTest("Wren skeleton not pulled from LFS")
        from tools.mocap.studio.clean import glb
        take = glb.load(str(self.SKELETON), "Gait_Walk")
        self.assertEqual(gate.run(take)["items"]["5_joints"]["status"], "not-measurable")
        # the DEF- subset cannot be exported back; the retargeter's full joint list can
        from tools.mocap.studio.retarget.clip import import_glb
        full = import_glb(str(self.SKELETON), "Gait_Walk")
        item = gate.run(full, clip="Gait_Walk")["items"]["5_joints"]
        self.assertIn("Gait_Walk:", item["detail"], item)


class Gate(unittest.TestCase):
    def test_nothing_passes_silently(self):
        report = gate.run(motion(*make(30)))
        for name in ("6_similarity", "7_timing", "9_grip", "10_honesty"):
            self.assertEqual(report["items"][name]["status"], "not-measurable", name)
        self.assertEqual(report["verdict"], "INCOMPLETE")

    def test_similarity_to_2d_points(self):
        arm = wave(60, 45)
        take = motion(*make(60, LeftArm=arm, RightArm=-arm, LeftLeg=wave(60, 20, axis=0)))
        view = Rotation.from_euler("x", 180, degrees=True) * Rotation.from_euler("y", 35, degrees=True)
        cam = view.apply(take.pos.reshape(-1, 3)) + [0, 1, 4]
        kp = (1200 * cam[:, :2] / cam[:, 2:] + [640, 360]).reshape(60, -1, 2)
        vis = np.ones(kp.shape[:2])
        vis[:, NAMES.index("RightHand")] = 0
        other = motion(*make(60, LeftArm=-arm, RightArm=arm, LeftLeg=wave(60, 20, axis=0)))
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "a.kp2d.npz")
            np.savez(path, kp=kp, vis=vis, size=np.array([1280, 720]))
            good = gate.run(take, kp2d=path)["items"]
            bad = gate.run(other, kp2d=path)["items"]
        self.assertEqual(good["6_similarity"]["status"], "pass", good["6_similarity"])
        self.assertIn("r_forearm", good["6_similarity"]["detail"].split("hidden:")[1])
        self.assertEqual(bad["6_similarity"]["status"], "fail", bad["6_similarity"])
        self.assertEqual(good["10_honesty"]["status"], "fail")  # unseen hand claimed as measured

    def test_grip(self):
        take = motion(*make(30))
        palm = (take.pos[:, NAMES.index("RightHand")] + take.pos[:, NAMES.index("RightHandMiddle1")]) / 2
        take.meta["grips"] = {"r": (palm + [0.05, 0, 0]).tolist()}
        self.assertEqual(gate.run(take)["items"]["9_grip"]["status"], "fail")

    def test_save_and_command_line(self):
        from tools.mocap.studio.clean.__main__ import main
        with tempfile.TemporaryDirectory() as folder:
            a, b = str(Path(folder) / "a.npz"), str(Path(folder) / "b.npz")
            motion(*make(30)).save(a)
            main([a, b])
            self.assertEqual(Motion.load(b).frames, 30)
            self.assertIn(gate.main([b]), (1, 2))


if __name__ == "__main__":
    unittest.main()
