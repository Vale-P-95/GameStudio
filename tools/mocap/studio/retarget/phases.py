"""Cut a retargeted take into the clips the game plays (names and lengths of player_animator.gd).

Jump_Start / Jump_Loop / Jump_Land, Roll, Sprint_Stop and one-cycle gaits (Gait_Walk, Gait_Jog,
Gait_Sprint). The capsule moves Wren, so every clip is in place; the ground path taken out is
kept in meta["root_path"]. Ranges are found in the take and can be given by hand as
"source frame:clip frame" knots.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
from scipy.spatial.transform import Rotation

from ..clean import rig as kin
from ..motion import CONTACTS, Motion
from . import body
from .constraints import points_array, points_json
from .rig import SIDES, Rig
from .solve import spans, unit, wrist_line

# Frames at 30 fps. The game stretches one-shots to its own timers (jump 0.25 s, land and hard
# landing 0.3, skid 0.28, roll 0.55), so what matters is the pace inside the clip.
LENGTHS = {"Jump_Start": 9, "Jump_Loop": 25, "Jump_Land": 22, "Roll": 27, "Sprint_Stop": 12,
           "Gait_Walk": 21, "Gait_Jog": 21, "Gait_Sprint": 21}
GAITS = {"walk": "Gait_Walk", "jog": "Gait_Jog", "sprint": "Gait_Sprint"}
KINDS = ("jump", "roll", "brake", *GAITS)


def parse_knots(text: str) -> list[tuple[float, int]]:
    """"0:0,12:4,30:26" -> [(source, clip), ...], both increasing, clip starting at 0."""
    knots = [(float(a), int(b)) for a, b in (k.split(":") for k in text.split(",") if k)]
    if len(knots) < 2 or knots[0][1] != 0 or any(b[1] <= a[1] or b[0] < a[0] for a, b in zip(knots, knots[1:])):
        raise ValueError(f"knots must be source:clip pairs, increasing, clip from 0: {text!r}")
    return knots


def warp(knots: list[tuple[float, int]]) -> np.ndarray:
    """Source frame of every clip frame."""
    src, out = zip(*knots)
    return np.interp(np.arange(out[-1] + 1), out, src)


def _rebuild(take: Motion, Q: np.ndarray, off: np.ndarray, **changes) -> Motion:
    D, pos = kin.fk(take.parents, Q, off)
    return replace(take, pos=pos, rot=kin.quats(D), **changes)


def sample(take: Motion, frames: np.ndarray) -> Motion:
    """The take at (fractional) source frames: joints turn, bones keep their length."""
    at = np.clip(np.asarray(frames, float), 0, take.frames - 1)
    i = np.floor(at).astype(int)
    k = np.minimum(i + 1, take.frames - 1)
    w = at - i
    Q, off = kin.to_local(take)
    J = Q.shape[1]
    a, b = Rotation.from_quat(Q[i].reshape(-1, 4)), Rotation.from_quat(Q[k].reshape(-1, 4))
    step = (a.inv() * b).as_rotvec() * np.repeat(w, J)[:, None]
    q = (a * Rotation.from_rotvec(step)).as_quat().reshape(len(at), J, 4)
    lerp = lambda v: v[i] + (v[k] - v[i]) * w.reshape((-1,) + (1,) * (v.ndim - 1))
    near = np.round(at).astype(int)
    meta = dict(take.meta, source_frames=[round(float(v), 2) for v in at])
    if meta.get("root_path"):
        meta["root_path"] = np.round(lerp(np.array(meta["root_path"])), 4).tolist()
    if meta.get("grips"):  # a point between a held and a free frame takes the nearer one
        meta["grips"] = {}
        for side, points in take.meta["grips"].items():
            p = points_array(points)
            mixed = lerp(p)
            mixed[~np.isfinite(mixed[:, 0])] = p[near][~np.isfinite(mixed[:, 0])]
            meta["grips"][side] = points_json(mixed)
    if meta.get("grip_report"):
        meta["grip_report"] = [
            dict(entry, frames=[int(a), int(b)]) for entry in take.meta["grip_report"]
            for a, b in spans((near >= entry["frames"][0]) & (near <= entry["frames"][1]))]
    keys = np.array(sorted({int(np.abs(at - key).argmin()) for key in take.keyposes if at.min() <= key <= at.max()}), int)
    return _rebuild(take, kin.continuous(q), lerp(off), conf=np.minimum(take.conf[i], take.conf[k]),
                    contacts=take.contacts[near].copy(), keyposes=keys, meta=meta)


def limit_pops(take: Motion, degrees: float = 40.0) -> Motion:
    """Spread joint turns faster than `degrees` a frame, which time compression can create: the
    whole pose of that frame moves toward its neighbours, so elbows and knees stay hinges."""
    Q, off = kin.to_local(take)
    T, J = Q.shape[:2]
    for _ in range(60):
        D, _pos = kin.fk(take.parents, Q, off)
        world = Rotation.from_matrix(D.reshape(-1, 3, 3)).as_quat().reshape(T, J, 4)
        step = kin.angle_between(world[1:], world[:-1]).max(1)
        bad = [i for i in range(1, T - 1) if max(step[i - 1], step[i]) > degrees]
        if not bad:
            break
        for i in bad:
            a, b = Rotation.from_quat(Q[i - 1]), Rotation.from_quat(Q[i + 1])
            mid = a * Rotation.from_rotvec((a.inv() * b).as_rotvec() * 0.5)
            here = Rotation.from_quat(Q[i])
            Q[i] = (here * Rotation.from_rotvec((here.inv() * mid).as_rotvec() * 0.5)).as_quat()
    return _rebuild(take, kin.continuous(Q), off)


def moving_joints(take: Motion) -> np.ndarray:
    """[J] bool: every joint but a static "root" bone."""
    return np.array([not (p < 0 and n.lower() == "root") for n, p in zip(take.names, take.parents)])


def shift(take: Motion, move: np.ndarray) -> Motion:
    """Every joint but the static root moved by move [T,3]; grips and root_path follow."""
    pos = take.pos.copy()
    pos[:, moving_joints(take)] += move[:, None]
    meta = dict(take.meta)
    if meta.get("grips"):
        meta["grips"] = {s: points_json(points_array(p) + move) for s, p in meta["grips"].items()}
    path = np.array(meta.get("root_path") or np.zeros((take.frames, 2)))
    meta["root_path"] = np.round(path - move[:, [0, 2]], 4).tolist()
    meta["in_place"] = True
    return replace(take, pos=pos, meta=meta)


def in_place(take: Motion, rig: Rig, height: np.ndarray | None = None, linear: bool = False) -> Motion:
    """Hips over the origin (`linear`: only the straight travel is removed, the sway stays) and,
    when `height` [T] is given, hips at that height (the game, not the clip, makes her fly)."""
    hips, rest = rig.roles["hips"], rig.rest_pos[rig.roles["hips"]]
    move = np.zeros((take.frames, 3))
    k = np.arange(take.frames)
    for axis in (0, 2):
        p = take.pos[:, hips, axis]
        if linear and take.frames > 1:
            p = np.polyval(np.polyfit(k, p, 1), k)
        move[:, axis] = rest[axis] - p
    if height is not None:
        move[:, 1] = height - take.pos[:, hips, 1]
    return shift(take, move)


def air_span(take: Motion, rig: Rig) -> tuple[int, int]:
    """(take-off, landing): the last frame with a foot near the ground before the highest point of
    the hips, and the first one after it. Read from heights: captured contacts drop out in runs."""
    y = take.pos[:, rig.roles["hips"], 1]
    feet = [rig.roles[f"foot.{s}"] for s in SIDES]
    low = take.pos[:, feet, 1].min(1) < rig.rest_pos[feet[0], 1] + 0.07
    apex = int(y.argmax())
    before, after = np.flatnonzero(low[:apex]), np.flatnonzero(low[apex:])
    if not len(before) or not len(after) or low[apex]:
        raise ValueError("no flight found (the feet stay down at the top of the hips): "
                         "give --takeoff and --landing")
    return int(before[-1]), apex + int(after[0])


def jump(take: Motion, rig: Rig, takeoff: int | None = None, landing: int | None = None) -> dict:
    """Jump_Start (load and push), Jump_Loop (air pose, closing), Jump_Land (absorb and up)."""
    if takeoff is None or landing is None:
        found = air_span(take, rig)
        takeoff, landing = takeoff if takeoff is not None else found[0], landing if landing is not None else found[1]
    T, hips = take.frames, rig.roles["hips"]
    stand = rig.rest_pos[hips, 1] - 0.02
    up = stand + 0.03
    end = max(min(takeoff + 4, landing - 1), 1)

    ids = np.linspace(max(takeoff - 28, 0), end, LENGTHS["Jump_Start"])
    y = take.pos[:, hips, 1]
    w = np.clip((ids - takeoff) / max(1, end - takeoff), 0, 1)
    start = in_place(sample(take, ids), rig, np.interp(np.minimum(ids, takeoff), np.arange(T), y) * (1 - w) + up * w)

    last = max(landing - 4, end + 2)
    first = max(last - 12, end)
    there = np.linspace(first, last, (LENGTHS["Jump_Loop"] - 1) // 2 + 1)
    ids = np.concatenate([there, there[::-1][1:]])
    loop = in_place(sample(take, ids), rig, np.full(len(ids), up))

    after = lambda n: min(landing + n, T - 1)
    ids = warp([(landing, 0), (after(8), 8), (after(10), 9), (after(27), LENGTHS["Jump_Land"] - 1)])
    land = in_place(sample(take, ids), rig)
    for clip in (start, loop, land):
        clip.meta.update(takeoff=int(takeoff), landing=int(landing))
    loop.meta["loop"] = True
    return {"Jump_Start": start, "Jump_Loop": loop, "Jump_Land": land}


def roll(take: Motion, rig: Rig, knots: list | None = None, frames: int = 0) -> dict:
    """From the drop of the hips to the recovery, hips over the origin."""
    if not knots:
        y = take.pos[:, rig.roles["hips"], 1]
        low = y < 0.85 * np.percentile(y, 90)
        if not low.any():
            raise ValueError("the hips never drop: give --knots")
        a, b = max(spans(low), key=lambda s: np.ptp(y[s[0]:s[1] + 1]))
        n = frames or LENGTHS["Roll"]
        knots = [(max(a - 10, 0), 0), (min(b + 6, take.frames - 1), n - 1)]
    return {"Roll": in_place(sample(take, warp(knots)), rig)}


def brake(take: Motion, rig: Rig, knots: list | None = None, frames: int = 0) -> dict:
    """Sprint_Stop: from the last full-speed frame to standing."""
    if not knots:
        path = take.pos[:, rig.roles["hips"]][:, [0, 2]].copy()
        if take.meta.get("root_path"):
            path = path + np.array(take.meta["root_path"])
        speed = np.r_[0, np.linalg.norm(np.diff(path, axis=0), axis=1)] * take.fps
        speed = np.convolve(np.pad(speed, 3, mode="edge"), np.ones(7) / 7, "valid")
        fast = np.flatnonzero(speed > 0.7 * speed.max())
        a = max(int(fast[-1]) - 4, 0)  # the plant starts before the hips slow
        slow = np.flatnonzero(speed[a:] < 0.15 * speed.max())
        if speed.max() < 0.8 or not len(slow):
            raise ValueError("no run followed by a stop found: give --knots")
        n = frames or LENGTHS["Sprint_Stop"]
        knots = [(a, 0), (min(a + int(slow[0]) + 4, take.frames - 1), n - 1)]
    return {"Sprint_Stop": in_place(sample(take, warp(knots)), rig)}


def find_cycle(take: Motion, rig: Rig, shortest: int = 12, longest: int = 45) -> tuple[int, int]:
    """(start, period): the moving stretch whose end pose is closest to its start. Stretches that
    hardly travel or hardly swing the legs (standing still repeats very well) are left out."""
    Q, _ = kin.to_local(take)
    major = [j for n, j in rig.roles.items() if j >= 0 and n.split(".")[0] in ("thigh", "shin", "upper_arm", "forearm")]
    pose = Q[:, major].reshape(take.frames, -1)
    path = take.pos[:, rig.roles["hips"]][:, [0, 2]]
    if take.meta.get("root_path"):
        path = path + np.array(take.meta["root_path"])
    foot = [rig.roles[f"foot.{s}"] for s in SIDES]
    stride = take.pos[:, foot[0]] - take.pos[:, foot[1]]
    ahead = np.sum(stride[:, [0, 2]] * unit(path[-1] - path[0]), 1)  # which foot leads
    top = min(longest, take.frames - 4)
    found = []
    for p in range(shortest, top + 1):
        for i in range(take.frames - p - 2):
            swing = ahead[i:i + p]
            speed = np.linalg.norm(path[i + p] - path[i]) * take.fps / p
            if swing.max() > 0.15 and swing.min() < -0.15 and speed > 0.4:  # one step of each foot
                cost = np.mean((pose[i:i + 3] - pose[i + p:i + p + 3]) ** 2) / max(pose[i:i + p].var(0).mean(), 1e-6)
                found.append((float(cost), i, p))
    if not found:
        raise ValueError("no stretch of walking or running with a step of each foot: give --knots")
    _, start, period = min(found)
    return start, period


def cycle(take: Motion, rig: Rig, kind: str = "walk", knots: list | None = None) -> dict:
    """One closed gait cycle on the spot, left foot forward at frame 0 as in the game's gaits."""
    if knots:
        start, period = int(knots[0][0]), int(knots[-1][0] - knots[0][0])
    else:
        start, period = find_cycle(take, rig)
    part = sample(take, np.arange(start, start + period + 1))
    hips = rig.roles["hips"]
    ground = part.pos[:, hips][:, [0, 2]]
    if part.meta.get("root_path"):  # a take already on the spot keeps its travel here
        ground = ground + np.array(part.meta["root_path"])
    travel = ground[-1] - ground[0]  # [x, z]
    part = in_place(part, rig, linear=True)

    Q, off = kin.to_local(part)  # spread what is left of the difference over the cycle
    w = np.linspace(0, 1, len(Q))
    for j in range(Q.shape[1]):
        q = Rotation.from_quat(Q[:, j])
        gap = (q[0] * q[-1].inv()).as_rotvec()
        Q[:, j] = (Rotation.from_rotvec(gap * w[:, None]) * q).as_quat()
    off = off - w[:, None, None] * (off[-1] - off[0])[None]
    Q, off = Q[:-1], off[:-1]

    closed = _rebuild(part, kin.continuous(Q), off, conf=part.conf[:-1], contacts=part.contacts[:-1],
                      keyposes=np.zeros(0, int), meta={k: v for k, v in part.meta.items() if k not in ("grips", "grip_report")})
    ahead = closed.pos[:, rig.roles["foot.L"], 2] - closed.pos[:, hips, 2]
    first = int(ahead.argmax())
    order = np.roll(np.arange(period), -first)
    out_frames = LENGTHS[GAITS[kind]]
    at = np.linspace(0, period, out_frames)
    lo = np.floor(at).astype(int)
    t = at - lo
    a, b = order[lo % period], order[(lo + 1) % period]
    J = Q.shape[1]
    qa, qb = Rotation.from_quat(Q[a].reshape(-1, 4)), Rotation.from_quat(Q[b].reshape(-1, 4))
    q = (qa * Rotation.from_rotvec((qa.inv() * qb).as_rotvec() * np.repeat(t, J)[:, None])).as_quat()
    conf = closed.conf[a]
    contacts = closed.contacts[np.where(t < 0.5, a, b)]
    path = np.outer(np.linspace(0, 1, out_frames), travel)
    meta = {k: v for k, v in closed.meta.items() if k != "source_frames"}
    meta.update(loop=True, in_place=True, root_path=np.round(path, 4).tolist(), cycle={
        "start": start, "period_frames": period, "captured_s": round(period / take.fps, 3),
        "speed_m_s": round(float(np.linalg.norm(travel) / ((out_frames - 1) / take.fps)), 2)})
    out = _rebuild(closed, kin.continuous(q.reshape(out_frames, J, 4)),
                   off[a] + (off[b] - off[a]) * t[:, None, None], conf=conf, contacts=contacts, meta=meta)
    return {GAITS[kind]: straighten_wrists(out, rig)}


def straighten_wrists(take: Motion, rig: Rig, degrees: float | None = None) -> Motion:
    """Free hands brought in line with the forearms (wren_motion_check allows 8 degrees in gaits)."""
    D = kin.matrices(take.rot).copy()
    Q, off = kin.to_local(take)
    local = kin.matrices(Q)
    for side in SIDES:
        fore, hand, knuckle = (rig.roles.get(f"{n}.{side}", -1) for n in ("forearm", "hand", "knuckle"))
        if knuckle < 0 or take.contacts[:, CONTACTS.index(f"hand_{side.lower()}")].any():
            continue
        line = take.pos[:, hand] - take.pos[:, fore]
        along = D[:, hand] @ (rig.rest_pos[knuckle] - rig.rest_pos[hand])
        R = wrist_line(line, along, degrees or rig.limits["wrist_line"])
        parent = D[:, take.parents[hand]]
        local[:, hand] = parent.transpose(0, 2, 1) @ R @ D[:, hand]
    return _rebuild(take, kin.quats(local), off)


def cut(take: Motion, rig: Rig, kind: str, knots: list | None = None, frames: int = 0,
        takeoff: int | None = None, landing: int | None = None, fix_body: bool = True) -> dict:
    """{clip name: Motion} for one kind of take ("jump", "roll", "brake", "walk", "jog", "sprint")."""
    if take.meta.get("stage") != "rig" or take.names != rig.names:
        raise ValueError("cutting needs a take already retargeted onto this skeleton")
    if kind == "jump":
        if knots:
            raise ValueError("a jump is cut at its take-off and landing: use --takeoff and --landing")
        clips = jump(take, rig, takeoff, landing)
    elif kind == "roll":
        clips = roll(take, rig, knots, frames)
    elif kind == "brake":
        clips = brake(take, rig, knots, frames)
    elif kind in GAITS:
        clips = cycle(take, rig, kind, knots)
    else:
        raise ValueError(f"unknown kind {kind}; one of {', '.join(KINDS)}")
    clips = {n: limit_pops(c) if n not in GAITS.values() else c for n, c in clips.items()}
    if not fix_body:
        return clips
    caps = body.capsules(rig)
    for name, clip in clips.items():
        fixed = body.fix(clip, rig, caps)
        if clip.meta.get("loop"):  # keep it closed
            fixed.pos[-1], fixed.rot[-1] = fixed.pos[0], fixed.rot[0]
        clips[name] = fixed
    return clips
