"""The cleanup of one take, stage by stage."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..motion import Motion
from . import feet, filters, grips, mesh, rig
from . import skid as skids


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
    skids: tuple = ()  # declared skids, {"foot": "l", "frames": [first, last]} in source frames
    auto_skid: bool = True  # also find the clear ones (braking)
    grip: bool = True  # put palms back on meta["grips"]


def apply_visibility(take: Motion, kp2d_path: str, mapping=None) -> Motion:
    """Lower the confidence of the joints a 2D reader says the video did not show."""
    _, vis, _ = rig.load_kp2d(kp2d_path, take, rig.Roles(take, mapping))
    conf = take.conf.copy()
    frames = min(len(vis), take.frames)
    conf[:frames] = np.fmin(conf[:frames], vis[:frames])
    meta = dict(take.meta, visibility=str(kp2d_path))
    return Motion(take.fps, take.names, take.parents, take.rest_pos, take.pos, take.rot, conf,
                  take.contacts, take.keyposes, meta)


def given_contacts(take: Motion):
    """[T,2] contacts the take already carries (the reader's, read on the pixels), or None.

    A raw GEM take only has flickering ones and contacts a previous cleanup had to guess are
    not evidence: both are detected again.
    """
    found = take.contacts[:, :2]
    guessed = take.meta.get("clean", {}).get("contacts_from") == "detected"
    if not found.any() or guessed or take.meta.get("from") == "gem-x":
        return None
    return found.copy()


def _state(parents, Q, off, points):
    D, pos = rig.fk(parents, Q, off)
    soles = [rig.sole_positions(D, pos, p) for p in points]
    return pos, soles


def _retime_grips(meta, source):
    """Report frame numbers and target points of the take's grips, moved to the warped timing."""
    frame = lambda f: int(np.argmin(np.abs(source - f)))
    for key in ("grips", "grip_report"):
        value = meta.get(key)
        if isinstance(value, list):
            meta[key] = [dict(g, frames=[frame(f) for f in g["frames"]]) for g in value]
        elif isinstance(value, dict):
            near = np.round(source).astype(int)
            meta[key] = {s: [points[i] for i in near] for s, points in value.items()}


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
    held = grips.capture(take, roles) if opt.grip else []
    wanted_skids = [dict(e, source="declared") for e in opt.skids]
    wanted_skids += [e for e in take.meta.get("skids", []) if e.get("source") != "auto"]
    skid = skids.mask(wanted_skids, T)
    points = mesh.soles(take, roles)  # the boot's own sole when the take has a mesh
    given = given_contacts(take)
    report["contacts_from"] = "detected" if given is None else "input"

    # 1. spans the source did not see; never a leg that stands on the ground (it would skate)
    planted = given
    if planted is None:
        pos, soles = _state(parents, Q, off, points)
        planted = feet.detect(soles, fps, feet.belt_velocity(soles, fps) if opt.in_place else (0.0, 0.0))
    legs = []
    for s in rig.SIDES:
        legs.append({roles[f"{s}_thigh"]} | rig.descendants(parents, roles[f"{s}_thigh"]))
    for j in range(J):
        bad = conf[:, j] < opt.fill_below
        for s in range(2):
            if j in legs[s]:
                bad = bad & ~planted[:, s]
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
        skid = np.concatenate([skid[:core]] * 3)
        given = None if given is None else np.concatenate([given[:core]] * 3)
        held = grips.retime(held, np.tile(np.arange(core), 3))
        if held and travel.any():  # world targets move on with a travelling cycle
            step = travel.sum(0)  # joints that do not move were zeroed
            turns = np.repeat([-1, 0, 1], core)[:, None]
            held = [dict(g, local=g["local"] + turns * step) if g["anchor"] is None else g for g in held]
    N = len(Q)
    keys = [int(k) for k in take.keyposes]
    if opt.loop:
        keys = [k % core + c * core for c in range(3) for k in keys]

    # 4. de-jitter, leaving impacts and key poses alone
    if opt.dejitter:
        pos, soles = _state(parents, Q, off, points)
        belt = feet.belt_velocity(soles, fps) if opt.in_place else np.zeros(2)
        first = feet.detect(soles, fps, belt) if given is None else given
        impacts = [a for s in range(2) for a, _ in rig.spans(first[:, s]) if a > 0]
        keep = filters.protection(N, keys)
        landing = filters.protection(N, impacts)
        body = set(movers)
        for j in range(J):
            # a key pose the source did not see on this joint is not worth protecting
            guard = np.where(conf[:, j] >= 0.5, keep, 1.0)
            guard = np.minimum(guard, landing) if j in legs[0] | legs[1] or j in body else guard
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
        skid = skid[np.round(source).astype(int)]
        given = None if given is None else given[np.round(source).astype(int)]
        held = grips.retime(held, source)
        keys = [int(np.argmin(np.abs(source - k))) for k in keys]

    # 6. joint limits
    if opt.limits:
        Q, report["limits"] = filters.clamp_joints(Q, take.rest_pos, roles)

    # 7-8. ground level and contacts
    pos, soles = _state(parents, Q, off, points)
    belt = feet.belt_velocity(soles, fps) if opt.in_place else np.zeros(2)

    def supports(soles):
        """The given contacts (else the detected ones), plus the declared skid frames where the
        foot is down (whatever its speed). Given contacts are only trimmed, never re-detected."""
        above = feet.heights(soles, fps)
        found = feet.detect(soles, fps, belt) if given is None else given & (above < feet.MAX_LIFT)
        return found | (skid & (above < feet.OFF_HEIGHT))

    contacts = supports(soles)
    top = [j for j in range(J) if parents[j] < 0]
    if opt.ground and contacts.any():
        lift = feet.level(soles, contacts)
        for j in top:
            off[:, j, 1] += lift
        report["ground_shift_cm"] = [round(float(lift.min()) * 100, 1), round(float(lift.max()) * 100, 1)]
        pos, soles = _state(parents, Q, off, points)
        contacts = supports(soles)

    auto = np.zeros((N, 2), bool)
    if opt.auto_skid:
        auto = skids.detect(soles, contacts, feet.center_of_mass(pos, roles), fps, belt) & ~skid
    skidding = skid | auto

    # 9-10. balance of still poses and foot lock
    if opt.feet:
        fixes = [feet.lock_targets(soles[s], contacts[:, s], fps, belt, skid=skidding[:, s]) for s in range(2)]
        # a guessed contact that could only be held by straightening the leg has ended:
        # release its ends (contacts read on the picture stay as they are)
        for _ in range(12 if given is None else 0):
            released = False
            for s, side in enumerate(rig.SIDES):
                far = feet.out_of_reach(pos, roles, side, fixes[s])
                for a, b in rig.spans(contacts[:, s]):
                    for end in {a, b}:
                        if far[max(end - 1, a):min(end + 2, b + 1)].any():
                            contacts[end, s] = False
                            released = True
                fixes[s] = feet.lock_targets(soles[s], contacts[:, s], fps, belt, skid=skidding[:, s])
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

    # 11. hands back on their grips
    wanted = {}
    if held:
        Q, wanted = grips.solve(parents, Q, off, roles, held)

    if opt.loop:
        cut = slice(core, 2 * core + 1)
        Q, off, conf, contacts = Q[cut], off[cut], conf[cut], contacts[cut]
        skid, auto = skid[cut], auto[cut]
        wanted = {s: p[cut] for s, p in wanted.items()}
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
    meta.pop("skids", None)
    found = skids.entries(skid, "declared") + skids.entries(auto, "auto")
    if found:
        meta["skids"] = found
    if wanted:
        meta["grip_targets"] = grips.as_json(wanted)
        report["grip_error_cm"] = grips.errors(pos, roles, wanted)
        report["warnings"] += [f"grip {s} hand out of reach: {v} cm" for s, v in report["grip_error_cm"].items() if v > 2]
    if source is not None:  # the grips follow the new timing
        _retime_grips(meta, source)
        path = np.array(meta.get("root_path") or [])
        if len(path) == take.frames:  # the ground path follows the new timing
            meta["root_path"] = np.round(np.stack(
                [np.interp(source, np.arange(take.frames), path[:, a]) for a in range(2)], 1), 4).tolist()
    out = Motion(fps, take.names, parents, take.rest_pos, pos, rig.quats(D), conf, all_contacts,
                 np.array(keys, int), meta)
    out.validate()
    return out
