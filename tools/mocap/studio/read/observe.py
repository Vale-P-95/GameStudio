"""What MediaPipe sees in a picture: 2D pixels, 3D body points and hands, nothing guessed here.

World points are turned to y up, right handed, camera looking along -Z (metres, hip centred).
"""
from __future__ import annotations

import os
from dataclasses import dataclass

import cv2
import numpy as np

# Pose landmark indices (BlazePose, 33 points).
NOSE, EYE_L, EYE_R, EAR_L, EAR_R = 0, 2, 5, 7, 8
SH_L, SH_R, EL_L, EL_R, WR_L, WR_R = 11, 12, 13, 14, 15, 16
PINKY_L, PINKY_R, INDEX_L, INDEX_R, THUMB_L, THUMB_R = 17, 18, 19, 20, 21, 22
HIP_L, HIP_R, KN_L, KN_R, AN_L, AN_R = 23, 24, 25, 26, 27, 28
HEEL_L, HEEL_R, TOE_L, TOE_R = 29, 30, 31, 32
SIDES = {"Left": (SH_L, EL_L, WR_L), "Right": (SH_R, EL_R, WR_R)}
# Left/right partners, for undoing side swaps.
MIRROR = np.arange(33)
for _a, _b in ((1, 4), (2, 5), (3, 6), (7, 8), (9, 10), *((i, i + 1) for i in range(11, 33, 2))):
    MIRROR[_a], MIRROR[_b] = _b, _a
LEGS = [HIP_L, HIP_R, KN_L, KN_R, AN_L, AN_R, HEEL_L, HEEL_R, TOE_L, TOE_R]
ARMS = [EL_L, EL_R, WR_L, WR_R, PINKY_L, PINKY_R, INDEX_L, INDEX_R, THUMB_L, THUMB_R]

MODEL_DIR = os.environ.get("MOCAP_MODELS") or next((d for d in (os.path.expanduser("~/models"), "/home/user/models") if os.path.isdir(d)), os.path.expanduser("~/models"))
POSE_MODEL = "pose_landmarker_heavy.task"
HAND_MODEL = "hand_landmarker.task"


@dataclass
class Observation:
    """T pictures seen by MediaPipe (rows without a person are zeros with found=False)."""

    size: tuple[int, int]  # (width, height) in pixels
    px: np.ndarray  # [T,33,2] pixels
    world: np.ndarray  # [T,33,3] metres, y up
    vis: np.ndarray  # [T,33] 0..1, the model's own visibility x presence
    found: np.ndarray  # [T] bool
    hand_px: np.ndarray  # [T,2,21,2] pixels, hand 0 = left, 1 = right
    hand_world: np.ndarray  # [T,2,21,3] metres, y up
    hand_score: np.ndarray  # [T,2] 0 when the hand was not found


def empty(t: int, size: tuple[int, int]) -> Observation:
    """An observation that saw nothing."""
    return Observation(size, np.zeros((t, 33, 2)), np.zeros((t, 33, 3)), np.zeros((t, 33)),
                       np.zeros(t, bool), np.zeros((t, 2, 21, 2)), np.zeros((t, 2, 21, 3)), np.zeros((t, 2)))


def _model(name: str) -> str:
    path = os.path.join(MODEL_DIR, name)
    if not os.path.isfile(path):
        raise FileNotFoundError(f"{path} missing: download it (see tools/mocap/studio/read/README.md)")
    return path


class Reader:
    """Pose and hand landmarkers on CPU."""

    def __init__(self, video: bool, hands: bool = True):
        import mediapipe as mp  # heavy, only needed when actually reading pictures

        self.mp, self.video = mp, video
        vision = mp.tasks.vision
        base = mp.tasks.BaseOptions
        mode = vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE
        self.pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
            base_options=base(model_asset_path=_model(POSE_MODEL)), running_mode=mode))
        self.still = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
            base_options=base(model_asset_path=_model(POSE_MODEL)), min_pose_detection_confidence=0.3))
        self.hands = None
        if hands:
            self.hands = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
                base_options=base(model_asset_path=_model(HAND_MODEL)), num_hands=2,
                min_hand_detection_confidence=0.3, min_hand_presence_confidence=0.4))

    def close(self) -> None:
        """Free the models."""
        for m in (self.pose, self.still, self.hands):
            if m is not None:
                m.close()

    def _image(self, bgr):
        rgb = np.ascontiguousarray(bgr[:, :, ::-1])
        return self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)

    def see(self, obs: Observation, i: int, bgr: np.ndarray, ms: int = 0) -> None:
        """Fill row i of obs from one picture."""
        image = self._image(bgr)
        result = self.pose.detect_for_video(image, ms) if self.video else self.pose.detect(image)
        h, w = bgr.shape[:2]
        if result.pose_landmarks:
            self._store(obs, i, result, (0, 0, w, h))
        if obs.found[i]:
            self.see_hands(obs, i, bgr)

    def retry(self, obs: Observation, i: int, bgr: np.ndarray, box) -> None:
        """Second look on an enlarged crop (x0, y0, x1, y1), for small or lost people."""
        x0, y0, x1, y1 = _clip(box, bgr.shape)
        if x1 - x0 < 16 or y1 - y0 < 16:
            return
        crop = bgr[y0:y1, x0:x1]
        scale = max(1.0, 640 / max(crop.shape[:2]))
        crop = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        result = self.still.detect(self._image(crop))
        if result.pose_landmarks:
            self._store(obs, i, result, (x0, y0, crop.shape[1] / scale, crop.shape[0] / scale))
            self.see_hands(obs, i, bgr)

    def _store(self, obs, i, result, frame) -> None:
        x0, y0, w, h = frame
        flat, world = result.pose_landmarks[0], result.pose_world_landmarks[0]
        obs.px[i] = [[x0 + p.x * w, y0 + p.y * h] for p in flat]
        obs.world[i] = [[p.x, -p.y, -p.z] for p in world]
        obs.vis[i] = [p.visibility * p.presence for p in flat]
        obs.found[i] = True

    def see_hands(self, obs: Observation, i: int, bgr: np.ndarray) -> None:
        """Hands are too small in a full-body shot: look at an enlarged crop around each wrist."""
        if self.hands is None:
            return
        px = obs.px[i]
        torso = np.linalg.norm((px[SH_L] + px[SH_R]) / 2 - (px[HIP_L] + px[HIP_R]) / 2)
        for k, (side, (_, elbow, wrist)) in enumerate(SIDES.items()):
            forearm = np.linalg.norm(px[wrist] - px[elbow])
            half = max(0.75 * forearm, 0.3 * torso, 24.0)
            centre = px[wrist] + 0.35 * (px[wrist] - px[elbow])
            x0, y0, x1, y1 = _clip((*(centre - half), *(centre + half)), bgr.shape)
            if x1 - x0 < 16 or y1 - y0 < 16:
                continue
            crop = cv2.resize(bgr[y0:y1, x0:x1], None, fx=320 / (2 * half), fy=320 / (2 * half),
                              interpolation=cv2.INTER_CUBIC)
            result = self.hands.detect(self._image(crop))
            best = None
            for n, marks in enumerate(result.hand_landmarks):
                flat = np.array([[x0 + p.x * (x1 - x0), y0 + p.y * (y1 - y0)] for p in marks])
                away = np.linalg.norm(flat[0] - px[wrist])
                # The hand must start at this wrist. (The model's handedness is not used:
                # it is unreliable on small side-view hands, the body pose decides the side.)
                if away < max(0.45 * forearm, 0.15 * torso) and (best is None or away < best[0]):
                    best = (away, n, flat)
            if best is None:
                continue
            _, n, flat = best
            obs.hand_px[i, k] = flat
            obs.hand_world[i, k] = [[p.x, -p.y, -p.z] for p in result.hand_world_landmarks[n]]
            obs.hand_score[i, k] = result.handedness[n][0].score
        a, b = obs.hand_px[i]
        if obs.hand_score[i].all() and np.linalg.norm(a - b, axis=1).mean() < 0.05 * torso:
            # Both crops found the same hand: it belongs to the nearer wrist only.
            obs.hand_score[i, int(np.linalg.norm(a[0] - px[WR_L]) > np.linalg.norm(b[0] - px[WR_R]))] = 0


def _clip(box, shape):
    h, w = shape[:2]
    x0, y0, x1, y1 = box
    return int(max(0, x0)), int(max(0, y0)), int(min(w, x1)), int(min(h, y1))


def body_box(obs: Observation, i: int, margin: float = 0.25):
    """Square-ish box around the person of row i."""
    lo, hi = obs.px[i].min(0), obs.px[i].max(0)
    half = (hi - lo).max() * (0.5 + margin)
    mid = (lo + hi) / 2
    return (*(mid - half), *(mid + half))


def read_frames(frames: list[np.ndarray], fps: float, hands: bool = True) -> Observation:
    """Observe a whole clip, with a second look where the person was lost."""
    h, w = frames[0].shape[:2]
    obs = empty(len(frames), (w, h))
    reader = Reader(video=True, hands=hands)
    try:
        for i, frame in enumerate(frames):
            reader.see(obs, i, frame, int(round(i * 1000 / fps)))
        seen = np.flatnonzero(obs.found)
        for i in np.flatnonzero(~obs.found):
            if len(seen):
                near = seen[np.argmin(np.abs(seen - i))]
                if abs(near - i) <= fps / 2:
                    reader.retry(obs, i, frames[i], body_box(obs, near, 0.4))
    finally:
        reader.close()
    return obs




def read_video(path: str) -> tuple[list[np.ndarray], float]:
    """All the pictures of a clip and its rate."""
    capture = cv2.VideoCapture(path)
    fps = capture.get(cv2.CAP_PROP_FPS) or 30.0
    frames = []
    while True:
        ok, image = capture.read()
        if not ok:
            break
        frames.append(image)
    capture.release()
    if not frames:
        raise ValueError(f"no frames in {path}")
    return frames, fps


CAMERA_STILL = 0.02   # of the picture height: more drift than this and the camera moved


def people(frames: list[np.ndarray], samples: int = 12) -> float:
    """Share of sampled pictures that hold a second person (the reader follows only one)."""
    import mediapipe as mp

    vision = mp.tasks.vision
    finder = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=_model(POSE_MODEL)), num_poses=3))
    picked = np.unique(np.linspace(0, len(frames) - 1, samples).round().astype(int))
    crowded = 0
    try:
        for i in picked:
            rgb = np.ascontiguousarray(frames[i][:, :, ::-1])
            found = finder.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)).pose_landmarks
            h, w = frames[i].shape[:2]
            bodies = [np.array([[p.x * w, p.y * h] for p in marks]) for marks in found]
            crowded += distinct(bodies)
    finally:
        finder.close()
    return crowded / len(picked)


def distinct(bodies: list[np.ndarray]) -> bool:
    """True when two of the [33,2] poses are different people, not one person found twice."""
    for n, a in enumerate(bodies):
        for b in bodies[n + 1:]:
            hips = [p[[HIP_L, HIP_R]].mean(0) for p in (a, b)]
            torso = max(np.linalg.norm(p[[SH_L, SH_R]].mean(0) - p[[HIP_L, HIP_R]].mean(0)) for p in (a, b))
            if np.linalg.norm(hips[0] - hips[1]) > torso:
                return True
    return False


def camera_motion(frames: list[np.ndarray], obs: Observation | None = None) -> float | None:
    """Largest drift of the background from the first picture, in pixels.

    None when the background has too little texture to tell (a smooth studio backdrop).
    """
    height, width = frames[0].shape[:2]
    scale = min(1.0, 640 / width)
    grey = [cv2.cvtColor(cv2.resize(f, None, fx=scale, fy=scale), cv2.COLOR_BGR2GRAY) for f in frames]
    h, w = grey[0].shape
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], float).T
    total, worst, measured = np.eye(3), 0.0, 0
    for i in range(1, len(grey)):
        mask = np.full((h, w), 255, np.uint8)
        if obs is not None and obs.found[i - 1]:  # the person and the shadow are not background
            x0, y0, x1, y1 = _clip([v * scale for v in body_box(obs, i - 1, 0.1)], mask.shape)
            mask[y0:y1, x0:x1] = 0
            feet = int(obs.px[i - 1, [HEEL_L, HEEL_R, TOE_L, TOE_R], 1].max() * scale)
            mask[max(0, min(h, feet - h // 20)):] = 0
        points = cv2.goodFeaturesToTrack(grey[i - 1], 200, 0.02, 8, mask=mask)
        if points is None or len(points) < 20:
            continue
        moved, ok, _ = cv2.calcOpticalFlowPyrLK(grey[i - 1], grey[i], points, None)
        keep = ok.ravel() == 1
        if keep.sum() < 20:
            continue
        spread = np.percentile(points[keep, 0], 95, axis=0) - np.percentile(points[keep, 0], 5, axis=0)
        if spread[0] < 0.4 * w or spread[1] < 0.2 * h:  # one patch cannot speak for the camera
            continue
        step = cv2.estimateAffinePartial2D(points[keep], moved[keep])[0]
        if step is None:
            continue
        total = np.vstack([step, [0, 0, 1]]) @ total
        worst = max(worst, float(np.linalg.norm((total @ corners - corners)[:2], axis=0).max()))
        measured += 1
    return worst / scale if measured >= (len(grey) - 1) / 2 else None
