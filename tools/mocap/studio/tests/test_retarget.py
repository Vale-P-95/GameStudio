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
from tools.mocap.studio.retarget import export_clips, export_glb, import_glb, load_rig, retarget
from tools.mocap.studio.retarget import body, constraints as cons, gltf, metrics, phases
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


WREN = Path(__file__).resolve().parents[4] / "assets/art/3d/characters/wren/char_wren_v01.glb"
GAME = Path(__file__).resolve().parents[4] / "src/gameplay/player"


def walker(frames=80, period=24, speed=1.2):
    """A capture walking forward with bent wrists, feet down on the lower half of each step."""
    take = performer(frames)
    names, rest = take.names, take.rest_pos
    turns = np.tile(np.eye(3), (frames, len(names), 1, 1))
    phase = 2 * np.pi * np.arange(frames) / period
    contacts = np.zeros((frames, 4), bool)
    for f in range(frames):
        for i, (side, sign) in enumerate((("Left", 1), ("Right", -1))):
            swing = np.sin(phase[f]) * sign
            x = lambda a: Rotation.from_euler("x", a, degrees=True).as_matrix()
            arm = x(25 * swing) @ Rotation.from_euler("z", -75 * sign, degrees=True).as_matrix()
            bent = x(-40) @ arm
            for part, value in (("Leg", x(-30 * swing)), ("Shin", x(-30 * swing + 25 * max(swing * 0 + np.cos(phase[f]) * sign, 0))),
                                ("Arm", arm), ("ForeArm", arm), ("Hand", bent)):
                turns[f, names.index(side + part)] = value
            contacts[f, i] = np.cos(phase[f]) * sign <= 0
    pos = np.zeros((frames, len(names), 3))
    for f in range(frames):
        for j, p in enumerate(take.parents):
            pos[f, j] = rest[j] if p < 0 else pos[f, p] + turns[f, p] @ (rest[j] - rest[p])
    pos[:, :, 2] += speed * np.arange(frames)[:, None] / 30
    take.pos = pos
    take.rot = Rotation.from_matrix(turns.reshape(-1, 3, 3)).as_quat().reshape(frames, len(names), 4)
    take.contacts = contacts
    return take


def jumper(rig, take):
    """A retargeted take turned into a jump: flight and no foot contact between frames 40 and 55."""
    t = np.clip((np.arange(take.frames) - 39) / 16, 0, 1)
    out = phases.shift(take, np.outer(np.sin(np.pi * t), [0, 0.6, 0]))
    out.meta.pop("root_path")
    out.meta["in_place"] = False
    out.contacts[40:56, :2] = False
    return out


def wrist_angle(rig, take, side):
    R = Rotation.from_quat(take.rot[:, rig.roles[f"hand.{side}"]]).as_matrix()
    hand, fore, knuckle = (rig.roles[f"{n}.{side}"] for n in ("hand", "forearm", "knuckle"))
    a = take.pos[:, hand] - take.pos[:, fore]
    b = R @ (rig.rest_pos[knuckle] - rig.rest_pos[hand])
    cos = (a * b).sum(1) / np.linalg.norm(a, axis=1) / np.linalg.norm(b, axis=1)
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))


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
        report = {(g["type"], g["hand"]): g for g in take.meta["grip_report"]}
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

    def test_grip_points_are_saved_as_the_gate_reads_them(self):
        items = [{"type": "grip", "hand": "hand_r", "point": [-0.1, 1.15, 0.28], "frames": [5, 14]}]
        path, _, take = self.run_on("points", items)
        points = take.meta["grips"]["r"]
        self.assertEqual(len(points), take.frames)
        self.assertIsNone(points[0])
        self.assertEqual(take.meta["grip_report"][0]["frames"], [5, 14])
        hand = take.names.index("hand.R")
        fore = take.names.index("forearm.R")
        self.assertLess(np.linalg.norm(np.array(points[9]) - take.pos[9, hand]),
                        np.linalg.norm(take.pos[9, hand] - take.pos[9, fore]))
        out = self.dir / "points_clip.glb"
        export_glb(take, str(path), str(out), "held")
        back = import_glb(str(out), "held")
        self.assertEqual(back.meta["grips"], take.meta["grips"])
        self.assertTrue(back.contacts[5:15, CONTACTS.index("hand_r")].all())

    def test_jump_and_roll_clips_have_the_games_names_and_lengths(self):
        path, rig, take = self.run_on("cut")
        long = retarget(performer(100), rig, [{"type": "grip", "hand": "hand_r", "point": [-0.3, 1.2, 0.2],
                                               "frames": [0, 99]}], smooth=0)
        clips = phases.cut(jumper(rig, long), rig, "jump")
        self.assertEqual({n: c.frames for n, c in clips.items()},
                         {n: phases.LENGTHS[n] for n in ("Jump_Start", "Jump_Loop", "Jump_Land")})
        hips = rig.roles["hips"]
        for name, clip in clips.items():
            clip.validate()
            np.testing.assert_allclose(clip.pos[:, hips][:, [0, 2]], 0, atol=1e-6, err_msg=name)
            self.assertEqual(len(clip.meta["grips"]["r"]), clip.frames, name)
            self.assertEqual(clip.meta["grip_report"][0]["frames"], [0, clip.frames - 1], name)
        loop = clips["Jump_Loop"]
        self.assertLess(np.abs(loop.pos[0] - loop.pos[-1]).max(), 1e-6)
        self.assertLess(np.ptp(loop.pos[:, hips, 1]), 1e-6)
        rolled = phases.cut(take, rig, "roll", phases.parse_knots("0:0,8:12,19:26"))["Roll"]
        self.assertEqual(rolled.frames, 27)
        self.assertAlmostEqual(rolled.meta["source_frames"][12], 8.0)
        out = self.dir / "both.glb"
        export_clips(clips, str(path), str(out))
        self.assertEqual(import_glb(str(out), "Jump_Land").frames, 22)

    def test_walk_cycle_closes_in_place_with_straight_wrists(self):
        path = self.dir / "walk.glb"
        skeleton(path)
        rig = load_rig(str(path))
        rig.roles.update({f"knuckle.{s}": -1 for s in "LR"})
        take = retarget(walker(), rig, smooth=0)
        # the synthetic skeleton has no fingers: a knuckle 9 cm along the hand stands in
        rig, take = with_knuckles(rig, take)
        self.assertGreater(wrist_angle(rig, take, "L").max(), 20)
        clip = phases.cut(take, rig, "walk")["Gait_Walk"]
        self.assertEqual(clip.frames, 21)
        self.assertTrue(clip.meta["loop"])
        np.testing.assert_allclose(clip.pos[0], clip.pos[-1], atol=1e-6)
        self.assertLess(np.abs(clip.pos[:, rig.roles["hips"], 2]).max(), 0.01)
        for side in "LR":
            self.assertLess(wrist_angle(rig, clip, side).max(), 8.0)
        ahead = clip.pos[:, rig.roles["foot.L"], 2]
        self.assertGreater(ahead[0], ahead.max() - 0.04, "frame 0 is the left foot forward")
        self.assertAlmostEqual(clip.meta["cycle"]["period_frames"], 24, delta=2)

    def test_a_gait_cut_from_an_in_place_take_keeps_its_travel(self):
        path = self.dir / "walk_in_place.glb"
        skeleton(path)
        rig = load_rig(str(path))
        rig.roles.update({f"knuckle.{s}": -1 for s in "LR"})
        speeds = []
        for spot in (False, True):
            take = retarget(walker(), rig, smooth=0, in_place=spot)
            clip = phases.cut(take, rig, "walk", fix_body=False)["Gait_Walk"]
            speeds.append(clip.meta["cycle"]["speed_m_s"])
        self.assertGreater(speeds[0], 0.4)
        self.assertAlmostEqual(speeds[1], speeds[0], delta=0.05)

    def test_hands_leave_the_body_and_nothing_stays_underground(self):
        path = self.dir / "body.glb"
        skeleton(path)
        rig = load_rig(str(path))
        inside = [{"type": "grip", "hand": "hand_l", "point": [0.02, 1.15, 0.0], "frames": [5, 14]}]
        take = retarget(self.src, rig, inside, smooth=0)
        take.contacts[:, CONTACTS.index("hand_l")] = False  # a free hand that strayed into the chest
        caps = body.capsules(rig)
        before = body.check(take, rig, caps)
        fixed = body.fix(take, rig, caps)
        after = fixed.meta["body"]["after"]
        self.assertGreater(before["arm_in_body_cm.L"], 5)
        self.assertLess(after["arm_in_body_cm.L"], 1)
        sunk = phases.shift(retarget(self.src, rig, smooth=0), np.tile([0, -0.9, 0], (20, 1)))
        fixed = body.fix(sunk, rig, caps)
        self.assertGreater(fixed.meta["body"]["before"]["under_ground_cm"], 5)
        self.assertLess(fixed.meta["body"]["after"]["under_ground_cm"], 1)

    def test_body_correction_never_adds_a_snap(self):
        path = self.dir / "snap.glb"
        skeleton(path)
        rig = load_rig(str(path))
        inside = [{"type": "grip", "hand": "hand_l", "point": [0.02, 1.15, -0.02], "frames": [9, 10], "blend": 1}]
        take = retarget(self.src, rig, inside, smooth=0)  # the hand dives through the chest in two frames
        take.contacts[:, CONTACTS.index("hand_l")] = False
        fixed = body.fix(take, rig)
        added = turns(rig, fixed) - turns(rig, take)
        self.assertLess(added.max(), body.STEP_DEG + 0.5)

    def test_grip_eases_in_and_reports_what_it_cannot_reach(self):
        path = self.dir / "ease.glb"
        skeleton(path)
        rig = load_rig(str(path))
        src = performer(60)
        free = retarget(src, rig, smooth=0)
        for point in ([0.0, 3.0, 1.0], [0.3, 1.3, -0.6], [-0.6, 1.6, 0.0]):  # far, behind, across
            take = retarget(src, rig, [{"type": "grip", "hand": "hand_r", "point": point, "frames": [20, 40],
                                        "blend": 1}], smooth=0)
            added = turns(rig, take) - turns(rig, free)
            self.assertLess(added.max(), cons.STEP_DEG + 0.5, point)
        report = retarget(src, rig, [{"type": "grip", "hand": "hand_r", "point": [0, 3.0, 1.0],
                                      "frames": [20, 40]}], smooth=0).meta["grip_report"][0]
        self.assertFalse(report["reachable"])
        self.assertIn(30, report["unreachable_frames"])
        self.assertGreater(report["reach_short_cm_max"], 50)

    @unittest.skipUnless(WREN.exists() and WREN.stat().st_size > 1000, "needs the Wren model (git lfs)")
    def test_fingers_follow_the_capture_only_where_the_hand_was_seen(self):
        rig = load_rig(str(WREN))
        src = performer(40)
        bent = Rotation.from_euler("z", -60, degrees=True).as_matrix()  # the left index folds at its first joint
        rot = Rotation.from_quat(src.rot.reshape(-1, 4)).as_matrix().reshape(src.frames, -1, 3, 3)
        for n in ("2", "3", "4"):
            j = src.index(f"LeftHandIndex{n}")
            rot[:, j] = rot[:, src.index("LeftHandIndex1")] @ bent
        src.rot = Rotation.from_matrix(rot.reshape(-1, 3, 3)).as_quat().reshape(src.frames, -1, 4)
        j = rig.index("DEF-f_index.01.L")

        def bend(take):
            hand = Rotation.from_quat(take.rot[:, rig.roles["hand.L"]])
            return np.degrees((hand.inv() * Rotation.from_quat(take.rot[:, j])).magnitude())

        seen = bend(retarget(src, rig, smooth=0))
        src.conf[:] = np.where(np.char.startswith(np.array(src.names), "LeftHandIndex"), 0.15, 1.0)
        unseen = bend(retarget(src, rig, smooth=0))
        self.assertGreater(seen.min(), 20)  # about 41 degrees in the capture, less the slack
        np.testing.assert_allclose(unseen, abs(rig.fingers[j]), atol=0.1)

    def test_weapon_socket_and_second_hand_on_the_haft(self):
        _, rig, _ = self.run_on("weapon")
        rig.sockets = {s: {"at": [0, -0.04, 0], "axis": [0, 0, 1]} for s in "LR"}
        items = [{"type": "grip", "weapon": "punt_pole", "hand": "hand_r", "point": [-0.15, 1.0, 0.3],
                  "axis": [1, 0, 0], "frames": [5, 14]},
                 {"type": "two_hands", "weapon": "punt_pole", "hand": "hand_r", "other": "hand_l",
                  "distance": 0.2, "frames": [5, 14]}]
        take = retarget(self.src, rig, items, smooth=0)
        for entry in take.meta["grip_report"]:
            self.assertTrue(entry["ok"], take.meta["grip_report"])
        with self.assertRaisesRegex(ValueError, "unknown weapon"):
            retarget(self.src, rig, [{"type": "grip", "weapon": "spoon", "hand": "hand_r", "point": [0, 1, 0],
                                      "frames": [0, 1]}])

    @unittest.skipUnless(WREN.exists() and WREN.stat().st_size > 1000, "needs the Wren model (git lfs)")
    def test_wren_volumes_come_from_the_mesh(self):
        rig = load_rig(str(WREN))
        caps = body.capsules(rig)
        self.assertTrue(0.05 < caps["chest"].rx < 0.16, caps["chest"].rx)
        self.assertTrue(0.015 < caps["forearm.L"].rx < 0.06, caps["forearm.L"].rx)
        self.assertGreater(caps["thigh.L"].rx, caps["forearm.L"].rx)

    def test_weapon_sockets_match_the_game(self):
        """The profile repeats the PoleSocket of player.tscn and EquipmentRig.off_hand_offset."""
        import json
        import re
        profile = json.loads((Path(cons.__file__).parent / "rigs" / "wren.json").read_text())["sockets"]
        scene = re.search(r'name="PoleSocket".*\ntransform = Transform3D\(([^)]*)\)', (GAME / "player.tscn").read_text())
        rig_code = (GAME / "equipment" / "equipment_rig.gd").read_text()
        v = [float(x) for x in scene.group(1).split(",")]
        np.testing.assert_allclose(profile["R"]["at"], v[9:], atol=1e-3)
        np.testing.assert_allclose(profile["R"]["axis"], -np.array(v[:9]).reshape(3, 3)[:, 2], atol=1e-3)
        self.assertIn("Vector3(%s, %s, 0.0)" % tuple(profile["L"]["at"][:2]), rig_code)


def turns(rig, take):
    """[T-1,6] degrees each arm joint turns against its parent from one frame to the next."""
    joints = [rig.roles[f"{n}.{s}"] for n in ("upper_arm", "forearm", "hand") for s in "LR"]
    out = []
    for j in joints:
        local = Rotation.from_quat(take.rot[:, take.parents[j]]).inv() * Rotation.from_quat(take.rot[:, j])
        out.append(np.degrees((local[:-1].inv() * local[1:]).magnitude()))
    return np.array(out).T


def with_knuckles(rig, take):
    """Add a knuckle joint under each hand (rest 9 cm further along the forearm line)."""
    names, parents, rest = list(rig.names), list(rig.parents), list(rig.rest_pos)
    pos, rot, conf = take.pos, take.rot, take.conf
    for s in "LR":
        h, f = rig.roles[f"hand.{s}"], rig.roles[f"forearm.{s}"]
        offset = 0.09 * (rig.rest_pos[h] - rig.rest_pos[f]) / np.linalg.norm(rig.rest_pos[h] - rig.rest_pos[f])
        rig.roles[f"knuckle.{s}"] = len(names)
        names.append(f"knuckle.{s}")
        parents.append(h)
        rest.append(rig.rest_pos[h] + offset)
        world = Rotation.from_quat(rot[:, h]).apply(offset)
        pos = np.concatenate([pos, (pos[:, h] + world)[:, None]], 1)
        rot = np.concatenate([rot, rot[:, h:h + 1]], 1)
        conf = np.concatenate([conf, conf[:, h:h + 1]], 1)
    rig.names, rig.parents, rig.rest_pos = names, np.array(parents), np.array(rest)
    rig.rest_rot = np.concatenate([rig.rest_rot, np.tile(np.eye(3), (2, 1, 1))])
    out = Motion(take.fps, names, rig.parents.copy(), rig.rest_pos.copy(), pos, rot, conf, take.contacts,
                 meta=take.meta)
    return rig, out


if __name__ == "__main__":
    unittest.main()
