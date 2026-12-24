"""Tests of the reader (no model files and no video needed: the pictures' landmarks are made up).

python -m unittest tools.mocap.studio.tests.test_read
"""
import os
import tempfile
import unittest

import cv2
import numpy as np
from scipy.spatial.transform import Rotation

from tools.mocap.studio.motion import Motion
from tools.mocap.studio.read import board, build, check, merge, observe
from tools.mocap.studio.read import observe as o
from tools.mocap.studio.read.confidence import OUTSIDE, fix_swaps, landmark_confidence
from tools.mocap.studio.read.events import contacts_from_pixels, key_poses
from tools.mocap.studio.read.skeleton import INDEX, NAMES, PARENTS, REST, fk, quats
from tools.mocap.studio.read.solve import body, calm, hand, unit

FOCAL, SIZE = 1536.0, (1280, 720)
LANDMARKS = {o.SH_L: "LeftArm", o.SH_R: "RightArm", o.EL_L: "LeftForeArm", o.EL_R: "RightForeArm",
             o.WR_L: "LeftHand", o.WR_R: "RightHand", o.HIP_L: "LeftLeg", o.HIP_R: "RightLeg",
             o.KN_L: "LeftShin", o.KN_R: "RightShin", o.AN_L: "LeftFoot", o.AN_R: "RightFoot",
             o.TOE_L: "LeftToeEnd", o.TOE_R: "RightToeEnd"}


def posed(turns: dict, yaw: float = 0.0):
    """[J,3,3] rotations: the whole body turned by yaw, then local turns (axis-angle degrees)."""
    local = {n: Rotation.from_rotvec(np.radians(v)).as_matrix() for n, v in turns.items()}
    rot = np.zeros((len(NAMES), 3, 3))
    for j, name in enumerate(NAMES):
        base = Rotation.from_euler("y", yaw, degrees=True).as_matrix() if PARENTS[j] < 0 else rot[PARENTS[j]]
        rot[j] = base @ local.get(name, np.eye(3))
    return rot


def landmarks(pos: np.ndarray) -> np.ndarray:
    """[33,3] where MediaPipe's points would be on a posed skeleton."""
    out = np.tile(pos[INDEX["Hips"]], (33, 1))
    for k, name in LANDMARKS.items():
        out[k] = pos[INDEX[name]]
    head = pos[INDEX["Head"]]
    out[o.EAR_L], out[o.EAR_R] = head + [0.08, 0.05, 0.0], head + [-0.08, 0.05, 0.0]
    out[o.EYE_L], out[o.EYE_R] = head + [0.03, 0.05, 0.09], head + [-0.03, 0.05, 0.09]
    out[o.NOSE] = head + [0, 0.03, 0.11]
    for toe, heel, ankle in ((o.TOE_L, o.HEEL_L, o.AN_L), (o.TOE_R, o.HEEL_R, o.AN_R)):
        out[heel] = [out[ankle, 0], out[toe, 1], out[ankle, 2] - 0.05]
    return out


def observe_poses(rots, roots):
    """Observation of posed skeletons by a pinhole camera looking along -Z."""
    obs = o.empty(len(rots), SIZE)
    pos = fk(np.array(rots), np.array(roots))
    for i in range(len(rots)):
        points = landmarks(pos[i])
        obs.px[i] = np.column_stack([FOCAL * points[:, 0] / -points[:, 2] + SIZE[0] / 2,
                                     -FOCAL * points[:, 1] / -points[:, 2] + SIZE[1] / 2])
        obs.world[i] = points - (points[o.HIP_L] + points[o.HIP_R]) / 2
        obs.vis[i], obs.found[i] = 0.99, True
    return obs, pos


def walking(frames=40):
    """A side-on walk towards +X, 4 m from the camera."""
    rots, roots = [], []
    for i in range(frames):
        s = np.sin(i / 6)
        rots.append(posed({"LeftLeg": [35 * s, 0, 0], "RightLeg": [-35 * s, 0, 0],
                           "LeftShin": [30, 0, 0], "RightShin": [30, 0, 0],
                           "LeftArm": [0, 0, -75], "RightArm": [0, 0, 75]}, yaw=90))
        roots.append([-1.0 + 0.04 * i, 0.0, -4.0])
    return rots, roots


def direction(points, a, b):
    return unit(points[INDEX[b]] - points[INDEX[a]])


class Solve(unittest.TestCase):
    def test_bone_directions_come_back(self):
        rot = posed({"LeftArm": [0, -40, -50], "LeftForeArm": [0, -70, 0], "RightArm": [30, 0, 60],
                     "LeftLeg": [-60, 0, 0], "LeftShin": [80, 0, 0], "Spine1": [15, 0, 0]}, yaw=35)
        pos = fk(rot[None], np.zeros((1, 3)))[0]
        got = fk(body(landmarks(pos))[None], np.zeros((1, 3)))[0]
        for a, b in (("LeftArm", "LeftForeArm"), ("LeftForeArm", "LeftHand"), ("RightArm", "RightForeArm"),
                     ("LeftLeg", "LeftShin"), ("LeftShin", "LeftFoot"), ("RightLeg", "RightShin")):
            self.assertGreater(direction(pos, a, b) @ direction(got, a, b), np.cos(np.radians(8)), f"{a}-{b}")

    def test_rest_pose_is_identity_for_the_legs(self):
        rot = body(landmarks(REST))
        for name in ("Hips", "LeftLeg", "LeftShin", "RightFoot"):
            self.assertLess(Rotation.from_matrix(rot[INDEX[name]]).magnitude(), np.radians(8), name)

    def test_straight_fingers_give_the_rest_palm(self):
        points = np.zeros((21, 3))
        wrist = REST[INDEX["LeftHand"]]
        for k, finger in enumerate(("Thumb", "Index", "Middle", "Ring", "Pinky")):
            names = ["1", "2", "3", "End"] if finger == "Thumb" else ["2", "3", "4", "End"]
            for n, part in enumerate(names):
                points[1 + 4 * k + n] = REST[INDEX[f"LeftHand{finger}{part}"]] - wrist
        palm, fingers = hand("Left", points)
        np.testing.assert_allclose(palm, np.eye(3), atol=1e-6)
        for name, m in fingers.items():
            self.assertLess(Rotation.from_matrix(m).magnitude(), 1e-6, name)

    def test_a_hidden_twist_flip_is_removed(self):
        rot = np.tile(np.eye(3), (7, 1, 1, 1))
        rot[3, 0] = Rotation.from_euler("x", 150, degrees=True).as_matrix()
        conf = np.full((7, 1), 0.2)
        np.testing.assert_allclose(calm(rot, conf)[3, 0], np.eye(3), atol=1e-6)


class Honesty(unittest.TestCase):
    def test_far_side_behind_the_body_is_flagged(self):
        rots, roots = walking(3)
        rots = [posed({"LeftArm": [0, 0, -88], "RightArm": [0, 0, 88]}, yaw=90)] * 3
        obs, _ = observe_poses(rots, roots[:1] * 3)
        conf = landmark_confidence(obs)[1]
        # facing +X, the left side is the far one (-Z): its hand hangs behind the hip
        self.assertLess(conf[o.EL_L], 0.5)
        self.assertGreater(conf[o.EL_R], 0.5)
        self.assertGreater(conf[o.KN_R], 0.5)

    def test_out_of_the_picture_is_flagged(self):
        obs, _ = observe_poses(*[x[:3] for x in walking()])
        obs.px[1, o.WR_R] = [-20, 300]
        self.assertLessEqual(landmark_confidence(obs)[1, o.WR_R], OUTSIDE)

    def test_swapped_legs_are_put_back(self):
        obs, _ = observe_poses(*walking(20))
        obs.px[:, :, 0] += 0  # legs apart in the picture around frame 9
        truth = obs.px.copy()
        obs.px[9, o.LEGS] = obs.px[9, o.MIRROR[o.LEGS]]
        if np.abs(truth[9, o.KN_L] - truth[9, o.KN_R]).max() > 60:
            self.assertIn(9, fix_swaps(obs)["legs"])
            np.testing.assert_allclose(obs.px[9], truth[9])
        else:
            self.fail("the fixture should have the knees apart at frame 9")


class Events(unittest.TestCase):
    def test_still_foot_on_the_ground_is_a_contact(self):
        feet = np.zeros((30, 2, 2, 2))
        feet[..., 1] = 600
        feet[:, 1, :, 0] = np.arange(30)[:, None] * 25  # right foot travels
        feet[:, 1, :, 1] = 450
        contacts = contacts_from_pixels(feet, np.ones((30, 2), bool), ppm=300, fps=30)
        self.assertTrue(contacts[:, 0].all())
        self.assertFalse(contacts[:, 1].any())

    def test_apex_is_a_key_pose(self):
        pos = np.tile(REST, (40, 1, 1))
        pos[:, :, 1] += (np.sin(np.linspace(0, np.pi, 40)) * 0.6)[:, None]
        keys, events = key_poses(pos, NAMES, 30)
        self.assertEqual(keys[0], 0)
        self.assertEqual(keys[-1], 39)
        self.assertTrue(any(e["type"] == "apex" and abs(e["frame"] - 20) <= 2 for e in events))


class Takes(unittest.TestCase):
    def test_video_take_keeps_the_contract_and_writes_the_pictures(self):
        obs, truth = observe_poses(*walking(25))
        take, seen, extra = build.motion_from_observation(obs, 24.0, 30.0)
        take.validate()
        self.assertEqual(take.names, NAMES)
        self.assertEqual(take.frames, 31)
        self.assertGreater(take.pos[-1, 0, 2] - take.pos[0, 0, 2], 0.5)  # walks forward, +Z
        self.assertTrue(take.hidden()[:, take.index("LeftEye")].all())  # never measured
        self.assertTrue(take.hidden()[:, take.index("LeftHandIndex2")].all())  # no hand seen
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "t.npz")
            pictures = [np.zeros((72, 128, 3), np.uint8)] * take.frames
            take.meta["frames"] = build.write_pictures(out, pictures, extra["kp"], extra["vis"], SIZE)
            take.save(out)
            self.assertEqual(Motion.load(out).meta["frames"], "t.frames")
            self.assertTrue(os.path.isfile(os.path.join(folder, "t.frames", "f00030.jpg")))
            with np.load(os.path.join(folder, "t.kp2d.npz")) as d:
                self.assertEqual(d["kp"].shape, (31, len(NAMES), 2))
                self.assertEqual(d["vis"].shape, (31, len(NAMES)))
            self.assertIn("limb_error_deg_mean", check.measure_file(out))

    def test_merge_finds_where_the_take_starts_and_keeps_its_motion(self):
        rots, roots = walking(48)
        obs, pos = observe_poses(rots, roots)  # the video, 30 fps here
        part = slice(9, 39)
        rot = np.array(rots[part])
        gem = Motion(30.0, list(NAMES), PARENTS.copy(), REST.copy(), pos[part] - pos[9, 0], quats(rot),
                     np.ones((30, len(NAMES))), np.zeros((30, 4), bool), meta={"from": "gem-x"})
        take, _, extra = merge.merge(gem, obs, 30.0)
        take.validate()
        self.assertAlmostEqual(take.meta["video_offset_s"], 0.3, delta=0.02)
        self.assertLess(take.meta["camera_error_px"], 3)
        np.testing.assert_allclose(take.pos[:, take.index("LeftShin")], gem.pos[:, gem.index("LeftShin")])
        self.assertTrue(take.hidden()[:, take.index("RightHandIndex3")].all())
        self.assertEqual(extra["kp"].shape, (30, len(NAMES), 2))

    def test_board_poses_stand_alone(self):
        rots, roots = walking(4)
        obs, _ = observe_poses(rots, roots)
        obs.found[2] = False
        take, _, _ = board.board_motion(obs)
        take.validate()
        self.assertEqual(list(take.keyposes), [0, 1, 3])
        self.assertTrue(take.hidden()[2].all())
        self.assertLessEqual(take.conf.max(), board.DEPTH_CAP)

    def test_merge_carries_a_seen_hand_onto_every_finger(self):
        rots, roots = walking(40)
        obs, pos = observe_poses(rots, roots)
        points = np.zeros((21, 3))
        for k, finger in enumerate(("Thumb", "Index", "Middle", "Ring", "Pinky")):
            names = ["1", "2", "3", "End"] if finger == "Thumb" else ["2", "3", "4", "End"]
            for n, part in enumerate(names):
                points[1 + 4 * k + n] = REST[INDEX[f"LeftHand{finger}{part}"]] - REST[INDEX["LeftHand"]]
        obs.hand_world[:, :] = points
        obs.hand_px[:, :] = obs.px[:, None, None, o.WR_L]
        obs.hand_score[:] = 0.9
        gem = Motion(30.0, list(NAMES), PARENTS.copy(), REST.copy(), pos - pos[0, 0], quats(np.array(rots)),
                     np.ones((40, len(NAMES))), np.zeros((40, 4), bool), meta={"from": "gem-x"})
        take, _, _ = merge.merge(gem, obs, 30.0)
        take.validate()

    def test_merge_does_not_trust_a_bone_whose_far_end_is_hidden(self):
        rots, roots = walking(40)
        obs, pos = observe_poses(rots, roots)
        obs.vis[:, o.WR_R] = 0.1
        gem = Motion(30.0, list(NAMES), PARENTS.copy(), REST.copy(), pos - pos[0, 0], quats(np.array(rots)),
                     np.ones((40, len(NAMES))), np.zeros((40, 4), bool), meta={"from": "gem-x"})
        take, _, _ = merge.merge(gem, obs, 30.0)
        self.assertLessEqual(take.conf[:, take.index("RightForeArm")].max(), merge.DISAGREE)

    def test_a_limb_along_the_view_is_not_measured(self):
        obs, _ = observe_poses(*[x[:1] for x in walking()])
        obs.px[0, o.EL_R] = obs.px[0, o.SH_R] + [2, 0]
        turned = build.foreshortened(np.ones((1, len(NAMES))), obs)
        self.assertLess(turned[0, INDEX["RightArm"]], 0.5)
        self.assertEqual(turned[0, INDEX["LeftLeg"]], 1)

    def test_panels_that_cannot_be_read_are_refused_or_flagged(self):
        obs, _ = observe_poses(*[x[:1] for x in walking()])
        px = obs.px[0]
        self.assertEqual(board.judge(px, px, None, SIZE), ("", ""))
        self.assertIn("whole", board.judge(px + [0, SIZE[1] / 2], px, None, SIZE)[0])
        self.assertIn("drawing", board.judge(px, px, np.zeros(SIZE[::-1], bool), SIZE)[0])
        torso = np.linalg.norm(px[[o.SH_L, o.SH_R]].mean(0) - px[[o.HIP_L, o.HIP_R]].mean(0))
        self.assertIn("human", board.judge(px, px + [torso, 0], None, SIZE)[0])
        self.assertTrue(board.judge(px, px + [0.3 * torso, 0], None, SIZE)[1])
        self.assertTrue(board.judge(px, None, None, SIZE)[1])

    def test_doubtful_panel_counts_as_not_measured(self):
        obs, _ = observe_poses(*[x[:2] for x in walking()])
        take, _, _ = board.board_motion(obs, {}, {1: "why"})
        self.assertTrue(take.hidden()[1].all())
        self.assertFalse(take.hidden()[0].all())

    def test_second_person_and_moving_camera_are_noticed(self):
        obs, _ = observe_poses(*[x[:1] for x in walking()])
        px = obs.px[0]
        self.assertFalse(observe.distinct([px, px + 5]))
        self.assertTrue(observe.distinct([px, px + [500, 0]]))
        wall = (np.random.default_rng(1).random((36, 64)) * 255).astype(np.uint8)
        wall = cv2.cvtColor(cv2.resize(wall, (640, 360), interpolation=cv2.INTER_CUBIC), cv2.COLOR_GRAY2BGR)
        self.assertLess(observe.camera_motion([wall] * 5), 1)
        moving = [np.roll(wall, 6 * i, axis=1) for i in range(5)]
        self.assertAlmostEqual(observe.camera_motion(moving), 24, delta=4)
        self.assertIsNone(observe.camera_motion([np.full((360, 640, 3), 128, np.uint8)] * 5))

    def test_panel_grid(self):
        self.assertEqual(board.grid("4x2", 100, 100), (4, 2, 8))
        self.assertEqual(board.grid("5", 2000, 600)[:2], (5, 1))
        self.assertEqual(len(board.split(np.zeros((600, 800, 3)), "3x2")), 6)


if __name__ == "__main__":
    unittest.main()
