"""GEM-X take (tools/mocap/extract.py npz) -> studio motion file.

python -m tools.mocap.studio.from_gem take.npz out.npz [video.mp4]

The result is always uniform 30 fps: frame n is second n/30 of the video. The input is an
extract.py npz, or a Motion this module wrote before the frame-rate repair existed.

GEM-X works on a 30 Hz timeline. Takes made with its own ffmpeg `fps=30` step on a 24 or 25 fps
video saw one picture in 5 (or 6) twice, so their motion stops and catches up with that period:
`pulse` finds it from the speed of the joints and `retime` removes it. Takes made by the current
tools/mocap/run.py hold the true video frames (`sample_fps` in the npz). Generated videos can
stutter by themselves (in the Higgsfield clips at 24 fps every fourth step is a fifth shorter), so
these are checked the same way before they are resampled to 30 fps.
"""
import sys

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import uniform_filter1d
from scipy.spatial.transform import Rotation, RotationSpline

from .motion import Motion

FPS = 30.0
PERIODS = (4, 5, 6)  # generated videos pulse every 4 pictures; 24 and 25 fps on 30: every 5 and 6
WINDOW = 25  # steps around a frame that say how strong the pulse is there

PARENT_OF = {"Hips": None, "Spine1": "Hips", "Spine2": "Spine1", "Chest": "Spine2", "Neck1": "Chest",
             "Neck2": "Neck1", "Head": "Neck2", "HeadEnd": "Head", "Jaw": "Head", "LeftEye": "Head",
             "RightEye": "Head"}
for side in ("Left", "Right"):
    PARENT_OF.update({f"{side}Shoulder": "Chest", f"{side}Arm": f"{side}Shoulder",
                      f"{side}ForeArm": f"{side}Arm", f"{side}Hand": f"{side}ForeArm",
                      f"{side}Leg": "Hips", f"{side}Shin": f"{side}Leg", f"{side}Foot": f"{side}Shin",
                      f"{side}ToeBase": f"{side}Foot", f"{side}ToeEnd": f"{side}ToeBase"})
    for finger in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        previous = f"{side}Hand"
        for part in ("1", "2", "3", "4", "End"):
            if finger == "Thumb" and part == "4":
                continue
            PARENT_OF[f"{side}Hand{finger}{part}"] = previous
            previous = f"{side}Hand{finger}{part}"


def speeds(pos: np.ndarray) -> np.ndarray:
    """[T-1] mean distance the joints travel between consecutive frames."""
    return np.linalg.norm(np.diff(pos, axis=0), axis=2).mean(1)


def autocorrelation(values: np.ndarray, lag: int) -> float:
    """Autocorrelation at one lag (mean removed)."""
    v = values - values.mean()
    total = float((v * v).sum())
    return float((v[lag:] * v[:-lag]).sum() / total) if total > 0 else 0.0


def pulsation(pos: np.ndarray, period: int) -> float:
    """Autocorrelation at `period` of the speed over its own running average: 0 is steady."""
    speed = speeds(pos)
    return autocorrelation(speed / np.maximum(uniform_filter1d(speed, period, mode="reflect"), 1e-9), period)


def pulse(pos: np.ndarray) -> tuple[int, np.ndarray] | None:
    """(period, [period] relative duration of each step) of a repeated-frame pattern, or None.

    The speed is divided by its own average over one period, so real accelerations drop out;
    what repeats with the same phase all along the take is the clock, not the performer.
    """
    speed = speeds(pos)
    found, best = None, 0.3
    for period in PERIODS:
        if len(speed) < 6 * period:
            continue
        ratio = speed / np.maximum(uniform_filter1d(speed, period, mode="reflect"), 1e-9)
        score = autocorrelation(ratio, period)
        steps = np.array([np.median(ratio[k::period]) for k in range(period)])
        steps /= steps.mean()
        if score > best and steps.min() < 0.85:
            found, best = (period, steps), score
    return found


def resample(take: Motion, times: np.ndarray, fps: float = FPS, count: int = 0) -> Motion:
    """The take, whose frames happened at `times` seconds (increasing), on a uniform clock."""
    count = count or int(np.floor(times[-1] * fps + 1e-6)) + 1
    at = np.clip(np.arange(count) / fps, times[0], times[-1])
    pos = CubicSpline(times, take.pos, axis=0)(at)
    rot = np.stack([RotationSpline(times, Rotation.from_quat(take.rot[:, j]))(at).as_quat()
                    for j in range(take.rot.shape[1])], 1)
    for f in range(1, count):
        rot[f][(rot[f] * rot[f - 1]).sum(1) < 0] *= -1
    near = np.abs(at[:, None] - times[None]).argmin(1)
    return Motion(fps, take.names, take.parents, take.rest_pos, pos, rot, take.conf[near],
                  take.contacts[near], meta=dict(take.meta))


def retime(take: Motion) -> Motion:
    """Undo a repeated-frame pattern. Frame numbers and length stay those of the video at 30 fps."""
    found = pulse(take.pos)
    if found is None:
        return take
    period, steps = found
    # GEM smooths the stutter more in some places than in others: measure its strength around
    # every step, from the steps of the same phase within WINDOW.
    speed = speeds(take.pos)
    ratio = speed / np.maximum(uniform_filter1d(speed, period, mode="reflect"), 1e-9)
    index = np.arange(len(ratio))
    local = np.array([np.median(ratio[(np.abs(index - i) <= WINDOW // 2) & ((index - i) % period == 0)])
                      for i in index])
    local /= np.maximum(uniform_filter1d(local, period, mode="reflect"), 1e-9)
    length = local / take.fps
    times = np.r_[0.0, np.cumsum(length)]
    times += (np.arange(take.frames) / take.fps - times).mean()
    keep = np.r_[True, length > 0.2 / take.fps]  # a step that took no time is the same picture twice
    part = Motion(take.fps, take.names, take.parents, take.rest_pos, take.pos[keep], take.rot[keep],
                  take.conf[keep], take.contacts[keep], meta=dict(take.meta))
    out = resample(part, times[keep], take.fps, take.frames)
    pos, rot = out.pos, out.rot
    meta = dict(take.meta)
    meta["retimed"] = {"period": period, "steps": np.round(steps, 3).tolist(),
                       "lag_before": round(pulsation(take.pos, period), 2),
                       "lag_after": round(pulsation(pos, period), 2)}
    return Motion(take.fps, take.names, take.parents, take.rest_pos, pos, rot, take.conf, take.contacts,
                  take.keyposes, meta)


def foot_contacts(names: list[str], pos: np.ndarray) -> np.ndarray:
    """[T,4] planted toes: slow and near the ground (hands are never claimed)."""
    toes = [names.index("LeftToeBase"), names.index("RightToeBase")]
    speed = np.linalg.norm(np.diff(pos[:, toes], axis=0, prepend=pos[:1, toes]), axis=2) * FPS
    contacts = np.zeros((len(pos), 4), bool)
    contacts[:, :2] = (speed < 0.5) & (pos[:, toes, 1] < 0.09)
    return contacts


def repair(take: Motion) -> Motion:
    """A GEM capture converted before: retimed when it still pulses, untouched otherwise."""
    if take.meta.get("from") != "gem-x" or "retimed" in take.meta or "sample_fps" in take.meta:
        return take
    fixed = retime(take)
    if fixed is not take:
        fixed.contacts = foot_contacts(fixed.names, fixed.pos)
    return fixed


def convert(path: str, video: str = "") -> Motion:
    """Camera-space GEM result to the studio space: Y up, pelvis facing +Z on average."""
    d = np.load(path, allow_pickle=False)
    names = [str(n) for n in d["names"]][1:]  # transforms carry a Root, positions do not
    missing = [n for n in names if n not in PARENT_OF]
    if missing:
        raise ValueError(f"unknown joints: {missing}")
    parents = np.array([names.index(PARENT_OF[n]) if PARENT_OF[n] else -1 for n in names])

    def orthonormal(m):
        u, _, vt = np.linalg.svd(m)
        return u @ vt

    rest = orthonormal(d["rest_T"][1:, :3, :3])
    world = orthonormal(d["cam_T"][:, 1:, :3, :3])
    flip = np.diag([1.0, -1.0, -1.0])  # OpenCV camera (y down, z away) -> y up
    hips = names.index("Hips")
    face = (flip @ world[:, hips] @ rest[hips].T @ [0, 0, 1]).mean(0)
    yaw = Rotation.from_euler("y", -np.arctan2(face[0], face[2])).as_matrix()
    turn = yaw @ flip
    delta = turn @ world @ rest.transpose(0, 2, 1)
    t, j = world.shape[:2]
    rot = Rotation.from_matrix(delta.reshape(-1, 3, 3)).as_quat().reshape(t, j, 4)
    for f in range(1, t):  # same hemisphere frame to frame
        rot[f][(rot[f] * rot[f - 1]).sum(1) < 0] *= -1
    pos = d["cam_P"] @ turn.T
    feet = [names.index(f"{s}{p}") for s in ("Left", "Right") for p in ("ToeBase", "ToeEnd")]
    floor = np.percentile(pos[:, feet, 1].min(1), 5)
    start = pos[0, hips] * [1, 0, 1]
    pos = pos - start - [0, floor, 0]
    rest_pos = d["rest_P"] - [0, d["rest_P"][:, 1].min(), 0]
    meta = {"stage": "capture", "source": video, "from": "gem-x",
            "note": "conf is 1 everywhere: GEM does not say what it guessed"}
    rate = float(d["sample_fps"]) if "sample_fps" in d.files else FPS
    take = Motion(rate, names, parents, rest_pos, pos, rot, np.ones((t, j)), np.zeros((t, 4), bool), meta=meta)
    if "sample_fps" in d.files:
        take.meta["sample_fps"] = rate
        take = retime(take)  # the video's own stutter, on the video's own frames
        if abs(rate - FPS) > 1e-3:
            take = resample(take, np.arange(take.frames) / rate)
    else:
        take = retime(take)
    take.contacts = foot_contacts(names, take.pos)
    take.validate()
    return take


def load(path: str, video: str = "") -> Motion:
    """A raw extract.py npz or a Motion file, clean and at 30 fps."""
    with np.load(path, allow_pickle=False) as data:
        raw = "cam_P" in data.files
    return convert(path, video) if raw else repair(Motion.load(path))


if __name__ == "__main__":
    result = load(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else "")
    result.save(sys.argv[2])
    if "retimed" in result.meta:
        print(f"ritmo riparato: {result.meta['retimed']}")
