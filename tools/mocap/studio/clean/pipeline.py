"""The cleanup of one take, stage by stage."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..motion import Motion
from . import feet, filters, rig


@dataclass
class Options:
    """What to do. The defaults are the conservative full cleanup."""

    loop: bool = False  # the take is one cycle: last frame = first frame
    in_place: bool = False  # a cycle on the spot: feet ride a treadmill
    keys: tuple = ()  # ((source frame, clip frame), ...) time warp
    fill_below: float = 0.3  # confidence under which a span is rebuilt by interpolation
    dejitter: bool = True
    despike: bool = True
    limits: bool = True
    ground: bool = True  # flat ground: remove height drift
    feet: bool = True
    balance: bool = True
    mapping: object = None


def apply_visibility(take: Motion, kp2d_path: str, mapping=None) -> Motion:
    """Lower the confidence of the joints a 2D reader says the video did not show."""
    _, vis, _ = rig.load_kp2d(kp2d_path, take, rig.Roles(take, mapping))
    conf = take.conf.copy()
    frames = min(len(vis), take.frames)
    conf[:frames] = np.fmin(conf[:frames], vis[:frames])
    meta = dict(take.meta, visibility=str(kp2d_path))
    return Motion(take.fps, take.names, take.parents, take.rest_pos, take.pos, take.rot, conf,
                  take.contacts, take.keyposes, meta)


def _state(parents, Q, off, roles, take):
    D, pos = rig.fk(parents, Q, off)
    soles = [rig.sole_positions(D, pos, rig.soles(take, roles, s)) for s in rig.SIDES]
    return pos, soles


def clean(take: Motion, options: Options = Options()) -> Motion:
    """Return the cleaned take; meta["clean"] says what was changed and what was made up."""
    take.validate()
    opt = options
    roles = rig.Roles(take, opt.mapping)
    parents, fps = take.parents, take.fps
    Q, off = rig.to_local(take)
    conf = take.conf.astype(float).copy()
    T, J = conf.shape
    report = {"filled": [], "spikes": 0, "limits": {}, "warnings": []}
    root = [j for j in range(J) if parents[j] < 0]
    movers = sorted(set(root + [roles["pelvis"]]))  # joints whose translation is motion

    # 1. spans the source did not see
    for j in range(J):
        bad = conf[:, j] < opt.fill_below
        if not bad.any():
            continue
        if bad.all():
            report["warnings"].append(f"{take.names[j]} never seen: left as given")
            continue
        Q[:, j] = filters.fill_gaps(Q[:, j], bad, True)
        if j in movers:
            off[:, j] = filters.fill_gaps(off[:, j], bad, False)
        report["filled"] += [[take.names[j], a, b] for a, b in rig.spans(bad)]

    # 2. one and two frame glitches
    if opt.despike:
        bad = filters.spikes(Q)
        for j in np.flatnonzero(bad.any(0)):
            Q[:, j] = filters.fill_gaps(Q[:, j], bad[:, j], True)
        report["spikes"] = int(bad.sum())

    # 3. cycles: close the gap, then work on three copies so filters and contacts wrap around
    core = T
    if opt.loop:
        for j in range(J):
            Q[:, j] = filters.close_loop(Q[:, j], True)
            off[:, j] = filters.close_loop(off[:, j], False, (0, 2) if parents[j] < 0 or j == roles["pelvis"] else ())
        core = T - 1
        travel = off[-1] - off[0]
        travel[[j for j in range(J) if j not in movers]] = 0
        travel[..., 1] = 0
        Q = np.concatenate([Q[:core]] * 3)
        off = np.concatenate([off[:core] + (k - 1) * travel for k in range(3)])
        conf = np.concatenate([conf[:core]] * 3)
        Q = rig.continuous(Q)
    N = len(Q)
    keys = [int(k) for k in take.keyposes]
    if opt.loop:
        keys = [k % core + c * core for c in range(3) for k in keys]

    # 4. de-jitter, leaving impacts and key poses alone
    if opt.dejitter:
        pos, soles = _state(parents, Q, off, roles, take)
        belt = feet.belt_velocity(soles, fps) if opt.in_place else np.zeros(2)
        first = feet.detect(soles, fps, belt)
        impacts = [a for s in range(2) for a, _ in rig.spans(first[:, s]) if a > 0]
        keep = filters.protection(N, keys)
        landing = filters.protection(N, impacts)
        legs = set()
        for s in rig.SIDES:
            legs |= {roles[f"{s}_thigh"]} | rig.descendants(parents, roles[f"{s}_thigh"])
        body = set(movers)
        for j in range(J):
            # a key pose the source did not see on this joint is not worth protecting
            guard = np.where(conf[:, j] >= 0.5, keep, 1.0)
            guard = np.minimum(guard, landing) if j in legs or j in body else guard
            Q[:, j] = filters.dejitter(Q[:, j], conf[:, j], guard, fps)
        for j in movers:
            off[:, j] = filters.smooth_track(off[:, j], np.minimum(keep, landing), fps)
        Q = rig.continuous(Q)

    # 5. time warp by key poses
    source = None
    if opt.keys:
        if opt.loop:
            raise ValueError("time warp of a loop is not supported: warp first, then clean with --loop")
        source = filters.warp_map(N, opt.keys)
        Q, off, conf = filters.resample(Q, off, conf, source)
        N = len(Q)
        core = N
        keys = [int(np.argmin(np.abs(source - k))) for k in keys]

    # 6. joint limits
    if opt.limits:
        Q, report["limits"] = filters.clamp_joints(Q, take.rest_pos, roles)

    # 7-8. ground level and contacts
    pos, soles = _state(parents, Q, off, roles, take)
    belt = feet.belt_velocity(soles, fps) if opt.in_place else np.zeros(2)
    contacts = feet.detect(soles, fps, belt)
    top = [j for j in range(J) if parents[j] < 0]
    if opt.ground and contacts.any():
        lift = feet.level(soles, contacts)
        for j in top:
            off[:, j, 1] += lift
        report["ground_shift_cm"] = [round(float(lift.min()) * 100, 1), round(float(lift.max()) * 100, 1)]
        pos, soles = _state(parents, Q, off, roles, take)
        contacts = feet.detect(soles, fps, belt)

    # 9-10. balance of still poses and foot lock
    if opt.feet:
        fixes = [feet.lock_targets(soles[s], contacts[:, s], fps, belt) for s in range(2)]
        # a contact that could only be held by straightening the leg has ended: release its ends
        for _ in range(12):
            released = False
            for s, side in enumerate(rig.SIDES):
                far = feet.out_of_reach(pos, roles, side, fixes[s])
                for a, b in rig.spans(contacts[:, s]):
                    for end in {a, b}:
                        if far[max(end - 1, a):min(end + 2, b + 1)].any():
                            contacts[end, s] = False
                            released = True
                fixes[s] = feet.lock_targets(soles[s], contacts[:, s], fps, belt)
            if not released:
                break
        shift = np.zeros((N, 2))
        if opt.balance and not opt.in_place:
            shift = feet.balance_shift(pos, soles, contacts, roles, roles.major(take), fps)
        move = np.zeros((N, 3))
        move[:, 0], move[:, 2] = shift[:, 0], shift[:, 1]
        move[:, 1] = -feet.pelvis_drop(parents, Q, off, roles, fixes)
        if np.abs(move).max() > 1e-6:
            # the pelvis moves, the ankles stay where the lock wants them
            pelvis = roles["pelvis"]
            D, _ = rig.fk(parents, Q, off)
            up = parents[pelvis]
            local = move if up < 0 else np.einsum("tba,tb->ta", D[:, up], move)
            off[:, pelvis] += local
            fixes = [f - move for f in fixes]
        for s, fix in zip(rig.SIDES, fixes):
            Q = feet.solve_leg(parents, Q, off, roles, s, fix)
        report["balance_shift_cm"] = round(float(np.linalg.norm(shift, axis=1).max()) * 100, 1)
        report["pelvis_drop_cm"] = round(float(-move[:, 1].min()) * 100, 1)

    if opt.loop:
        cut = slice(core, 2 * core + 1)
        Q, off, conf, contacts = Q[cut], off[cut], conf[cut], contacts[cut]
        keys = sorted({k - core for k in keys if core <= k < 2 * core})

    D, pos = rig.fk(parents, Q, off)
    all_contacts = np.zeros((len(Q), 4), bool)
    all_contacts[:, :2] = contacts
    if source is None:
        all_contacts[:, 2:] = take.contacts[:len(Q), 2:]
    else:
        all_contacts[:, 2:] = take.contacts[np.round(source).astype(int), 2:]
        report["warp"] = [round(float(s), 3) for s in source]
    report["belt"] = [round(float(v), 3) for v in belt]
    meta = dict(take.meta, clean=report, loop=opt.loop, in_place=opt.in_place)
    out = Motion(fps, take.names, parents, take.rest_pos, pos, rig.quats(D), conf, all_contacts,
                 np.array(keys, int), meta)
    out.validate()
    return out
