"""Gap filling, spike removal, de-jitter, loop closing, time warp and joint limits (local form)."""
from __future__ import annotations

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import binary_dilation, gaussian_filter1d
from scipy.signal import butter, sosfiltfilt
from scipy.spatial.transform import Rotation, Slerp

from . import rig


def unit(q):
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def lowpass(x, cutoff, fps):
    """Zero-phase Butterworth along time; short takes come back unchanged."""
    if len(x) < 13 or cutoff >= fps * 0.49:
        return x.copy()
    sos = butter(2, cutoff, fs=fps, output="sos")
    return sosfiltfilt(sos, x, axis=0, padlen=min(len(x) - 1, 12))


def fill_gaps(x, bad, is_quat):
    """Replace the bad frames of one track [T,D] by a cubic curve through the seen ones."""
    out = x.copy()
    T = len(x)
    good = ~bad
    if not good.any():
        return out
    for a, b in rig.spans(bad):
        if a == 0 or b == T - 1:  # nothing on one side: hold
            out[a:b + 1] = x[b + 1] if a == 0 else x[a - 1]
            continue
        p0, p1, n = x[a - 1], x[b + 1].copy(), b - a + 2
        if is_quat and p0 @ p1 < 0:
            p1 = -p1

        def slope(i, step):
            j = i + step * 3
            while (j < 0 or j >= T or not good[min(i, j):max(i, j) + 1].all()) and j != i:
                j -= step
            if j == i:
                return (p1 - p0) / n
            v = (x[i] - x[j]) / (i - j)
            return v if not is_quat or x[i] @ x[j] > 0 else (p1 - p0) / n

        chord = np.linalg.norm(p1 - p0) / n
        m0, m1 = slope(a - 1, -1), slope(b + 1, 1)
        for m in (m0, m1):  # limit the tangents so the curve cannot overshoot
            size = np.linalg.norm(m)
            if size > 2 * chord:
                m *= 2 * chord / max(size, 1e-12)
        s = (np.arange(1, n) / n)[:, None]
        curve = ((2 * s**3 - 3 * s**2 + 1) * p0 + (s**3 - 2 * s**2 + s) * n * m0
                 + (-2 * s**3 + 3 * s**2) * p1 + (s**3 - s**2) * n * m1)
        out[a:b + 1] = unit(curve) if is_quat else curve
    return out


def _around(one, t, width, reach=4):
    """[J] median frame-to-frame step next to frames t..t+width-1, the steps they touch left out."""
    steps_near = np.r_[one[max(t - 1 - reach, 0):t - 1], one[t + width:t + width + reach]]
    return np.median(steps_near, axis=0) if len(steps_near) else np.zeros(one.shape[1:])


def spikes(Q, min_deg=10.0, ratio=3.0):
    """[T,J] frames that jump away and come straight back (one or two frames long).

    The jump must also stand out from the motion around it: a fast foot strike is not a glitch.
    """
    T, J = Q.shape[:2]
    bad = np.zeros((T, J), bool)
    one = rig.angle_between(Q[1:], Q[:-1])
    for width in (1, 2):
        for t in range(1, T - width):
            a, b = Q[t - 1], Q[t + width]
            mid = unit(np.where(((a * b).sum(-1) < 0)[:, None], a - b, a + b))
            away = np.min([rig.angle_between(Q[t + k], mid) for k in range(width)], axis=0)
            base = rig.angle_between(a, b)
            hit = (away > min_deg) & (away > ratio * base / 2) & ~bad[t - 1]
            hit &= away > ratio * _around(one, t, width)
            bad[t:t + width] |= hit
    return bad


def steps(q, min_deg=12.0):
    """[T] frames around an abrupt, lasting change of pose (an impact): not to be smoothed.

    Abrupt means a single step well above the ones around it; fast steady motion is not a step.
    """
    T = len(q)
    out = np.zeros(T, bool)
    if T < 8:
        return out
    one = rig.angle_between(q[1:], q[:-1])
    for t in np.flatnonzero(one > min_deg) + 1:
        near = np.r_[one[max(t - 5, 0):max(t - 2, 0)], one[t + 1:t + 4]]
        if len(near) and one[t - 1] < 2.5 * np.median(near):
            continue
        before = unit(np.median(q[max(t - 3, 0):t], axis=0))
        after = unit(np.median(q[t:t + 3], axis=0))
        if rig.angle_between(before, after) > min_deg:
            out[t - 1:t + 1] = True
    return binary_dilation(out, iterations=1)


def protection(T, frames, reach=2):
    """[T] 0 on the protected frames and their neighbours, rising to 1 ``reach`` frames away."""
    w = np.ones(T)
    for f in frames:
        for d in range(-reach, reach + 1):
            if 0 <= f + d < T:
                w[f + d] = min(w[f + d], max(abs(d) - 1, 0) / reach)
    return w


def dejitter(q, conf, keep, fps, cutoff=6.0, speed_knee=250.0, cap=6.0):
    """One quaternion track [T,4] low-passed only where it is slow, unprotected or unsure.

    Never moves a frame more than ``cap`` degrees (more when confidence is low).
    """
    trust = np.clip(conf, 0, 1)
    sure = gaussian_filter1d(np.clip((trust - 0.5) / 0.4, 0, 1), 2.0)[:, None]  # no switching kinks
    smooth = unit(sure * lowpass(q, cutoff, fps) + (1 - sure) * lowpass(q, cutoff * 0.6, fps))
    slow = unit(lowpass(q, 2.5, fps))
    speed = np.r_[0, rig.angle_between(slow[1:], slow[:-1])] * fps
    weight = 1 / (1 + (speed / speed_knee) ** 4)
    weight = gaussian_filter1d(weight, 1.0) * keep
    weight[steps(q) & (trust >= 0.5)] = 0  # a jump the source guessed is not an impact
    # fade the protection so it does not itself make a kink
    weight = np.minimum(weight, gaussian_filter1d(weight, 0.8))
    off = np.maximum(rig.angle_between(q, smooth), 1e-9)
    limit = cap + (1 - gaussian_filter1d(trust, 2.0)) * 30
    weight = weight * limit * np.tanh(off / limit) / off  # soft cap: a hard one makes kinks
    sign = np.where((q * smooth).sum(-1, keepdims=True) < 0, -1, 1)
    return unit(q + weight[:, None] * (sign * smooth - q))


def smooth_track(x, keep, fps, cutoff=6.0, cap=0.02):
    """Positions [T,3] with the same protection; never moved more than ``cap`` metres."""
    delta = lowpass(x, cutoff, fps) - x
    size = np.linalg.norm(delta, axis=1, keepdims=True)
    delta *= np.minimum(1, cap / np.maximum(size, 1e-12))
    return x + delta * keep[:, None]


def close_loop(x, is_quat, travel_axes=()):
    """Spread the gap between last and first frame over the whole track so they match.

    Axes in ``travel_axes`` keep their net displacement (a cycle that walks forward).
    """
    T = len(x)
    ramp = np.linspace(0, 1, T)
    if is_quat:
        a, b = Rotation.from_quat(x[0]), Rotation.from_quat(x[-1])
        gap = (b.inv() * a).as_rotvec()
        fixed = Rotation.from_quat(x) * Rotation.from_rotvec(ramp[:, None] * gap)
        out = fixed.as_quat()
        out *= np.where((out * x).sum(1, keepdims=True) < 0, -1, 1)
        return out
    gap = x[0] - x[-1]
    gap[list(travel_axes)] = 0
    return x + ramp[:, None] * gap


def warp_map(T, pairs):
    """Source frame (float) for each clip frame, from [(source frame, clip frame)] key poses."""
    pairs = sorted((float(s), float(c)) for s, c in pairs)
    if not pairs:
        return np.arange(T, dtype=float)
    if pairs[0][0] > 0 and pairs[0][1] > 0:
        pairs.insert(0, (0.0, 0.0))
    if pairs[-1][0] < T - 1:
        pairs.append((T - 1.0, pairs[-1][1] + (T - 1 - pairs[-1][0])))
    src, clip = np.array(pairs).T
    if (np.diff(src) <= 0).any() or (np.diff(clip) <= 0).any():
        raise ValueError("key poses must increase in both source and clip frames")
    frames = np.arange(int(round(clip[0])), int(round(clip[-1])) + 1)
    return np.clip(PchipInterpolator(clip, src)(frames), 0, T - 1)


def resample(Q, off, conf, source):
    """Sample the local form at fractional source frames."""
    T, J = Q.shape[:2]
    t = np.arange(T)
    Q2 = np.stack([Slerp(t, Rotation.from_quat(Q[:, j]))(source).as_quat() for j in range(J)], axis=1)
    off2 = np.stack([np.stack([np.interp(source, t, off[:, j, a]) for a in range(3)], 1) for j in range(J)], 1)
    conf2 = conf[np.round(source).astype(int)]
    return rig.continuous(Q2), off2, conf2


# --- joint limits -----------------------------------------------------------

LIMITS = {"flex": 150.0, "back": 8.0, "off_hinge": 22.0, "wrist_bend": 65.0}
BENDS = {"elbow": ("upper_arm", "forearm", "hand", 1.0), "knee": ("thigh", "shin", "foot", -1.0)}


def hinge_frame(rest_pos, roles, side, kind):
    """(straight, bend, axis, lower-bone direction) at rest for an elbow or a knee."""
    up, low, end, sign = BENDS[kind]
    a, b, c = (rest_pos[roles[f"{side}_{r}"]] for r in (up, low, end))
    straight = (b - a) / np.linalg.norm(b - a)
    bend = np.array([0.0, 0.0, sign])
    bend -= straight * (bend @ straight)
    bend /= np.linalg.norm(bend)
    return straight, bend, np.cross(straight, bend), (c - b) / np.linalg.norm(c - b)


def hinge_angles(Q, rest_pos, roles, side, kind):
    """[T] flexion and [T] out-of-plane angle of an elbow or knee, from the local pose."""
    straight, bend, axis, lower = hinge_frame(rest_pos, roles, side, kind)
    low = BENDS[kind][1]
    d = Rotation.from_quat(Q[:, roles[f"{side}_{low}"]]).apply(lower)
    flex = np.degrees(np.arctan2(d @ bend, d @ straight))
    off = np.degrees(np.arcsin(np.clip(d @ axis, -1, 1)))
    return flex, np.where(np.abs(flex) > 20, off, 0.0)


def clamp_joints(Q, rest_pos, roles, limits=LIMITS):
    """Bring elbows, knees and wrists back inside their range. Returns (Q, {joint: frames})."""
    Q = Q.copy()
    touched = {}
    for side in rig.SIDES:
        for kind, (up, low, end, _) in BENDS.items():
            if any(f"{side}_{r}" not in roles for r in (up, low, end)):
                continue
            straight, bend, axis, lower = hinge_frame(rest_pos, roles, side, kind)
            j = roles[f"{side}_{low}"]
            flex, off = hinge_angles(Q, rest_pos, roles, side, kind)
            want_f = np.clip(flex, -limits["back"], limits["flex"])
            want_o = np.clip(off, -limits["off_hinge"], limits["off_hinge"])
            frames = np.flatnonzero((np.abs(want_f - flex) > 0.1) | (np.abs(want_o - off) > 0.1))
            for t in frames:
                f, o = np.radians([want_f[t], want_o[t]])
                target = np.cos(o) * (np.cos(f) * straight + np.sin(f) * bend) + np.sin(o) * axis
                now = Rotation.from_quat(Q[t, j])
                d = now.apply(lower)
                cross = np.cross(d, target)
                n = np.linalg.norm(cross)
                if n > 1e-9:
                    fix = Rotation.from_rotvec(cross / n * np.arctan2(n, d @ target))
                    Q[t, j] = (fix * now).as_quat()
            if len(frames):
                touched[f"{side}_{kind}"] = len(frames)
        if f"{side}_hand" in roles and f"{side}_palm" in roles:
            j = roles[f"{side}_hand"]
            along = rest_pos[roles[f"{side}_palm"]] - rest_pos[j]
            along /= np.linalg.norm(along)
            d = Rotation.from_quat(Q[:, j]).apply(along)
            bent = np.degrees(np.arccos(np.clip(d @ along, -1, 1)))
            frames = np.flatnonzero(bent > limits["wrist_bend"])
            for t in frames:
                cross = np.cross(d[t], along)
                fix = Rotation.from_rotvec(cross / np.linalg.norm(cross) * np.radians(bent[t] - limits["wrist_bend"]))
                Q[t, j] = (fix * Rotation.from_quat(Q[t, j])).as_quat()
            if len(frames):
                touched[f"{side}_wrist"] = len(frames)
    return rig.continuous(Q), touched
