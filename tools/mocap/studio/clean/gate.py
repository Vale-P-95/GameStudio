"""The yardstick of tools/mocap/studio/QUALITA.md, measured item by item.

python -m tools.mocap.studio.clean.gate <take.npz> [--kp2d f.kp2d.npz] [--json out.json]

Every item is "pass", "fail" or "not-measurable"; nothing passes by default.
Exit code: 0 all pass, 1 something fails, 2 nothing fails but something was not measured.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.signal import butter, sosfiltfilt
from scipy.spatial.transform import Rotation

from ..motion import Motion
from ..retarget.clip import export_glb
from . import feet, filters, grips, rig
from . import skid as skids

# Thresholds (see QUALITA.md for where they come from).
SLIDE_CM = 2.0
UNDER_CM = 1.0
POP_DEG = 45.0
JITTER_UPPER = 0.065  # share of angular-velocity energy above 8 Hz: spine, neck, head, arms
JITTER_LEGS = 0.20  # the same for thighs, shins and feet (foot strikes are real high frequency)
JITTER_FLOOR = 0.15  # deg per frame RMS above 8 Hz: under this a nearly still take cannot fail on the share
JITTER_HZ = 8.0
SIMILAR_DEG = 12.0
TIMING_FRAMES = 2
BALANCE_CM = 10.0
GRIP_CM = 2.0
UNSEEN = 0.5
REPO = Path(__file__).resolve().parents[4]
SEGMENTS = [(f"{s}_{a}", f"{s}_{b}") for s in rig.SIDES
            for a, b in (("upper_arm", "forearm"), ("forearm", "hand"), ("thigh", "shin"), ("shin", "foot"))]


def item(status, value=None, limit=None, detail=""):
    return {"status": status, "value": value, "limit": limit, "detail": detail}


def verdict(value, limit, detail=""):
    return item("pass" if value <= limit else "fail", round(float(value), 4), limit, detail)


def unknown(detail):
    return item("not-measurable", detail=detail)


class Context:
    """What several items need: soles, contacts and the local pose."""

    def __init__(self, take, mapping=None, contacts=None):
        self.take = take
        self.roles = rig.Roles(take, mapping)
        self.soles = [rig.sole_positions(rig.matrices(take.rot), take.pos, rig.soles(take, self.roles, s))
                      for s in rig.SIDES]
        self.Q, self.off = rig.to_local(take)
        self.belt = feet.belt_velocity(self.soles, take.fps) if take.meta.get("in_place") else np.zeros(2)
        if contacts is not None:
            self.contacts, self.contact_source = contacts[:, :2], "given"
        else:
            # lenient on speed: a sliding foot must still count as a supporting foot
            seen = feet.detect(self.soles, take.fps, self.belt, on_speed=1.0, off_speed=1.6)
            self.contacts = take.contacts[:, :2] | (seen & ~take.contacts[:, :2].any(0))
            if not take.contacts[:, :2].any():
                self.contact_source = "detected by the gate"
            else:
                self.contacts, self.contact_source = take.contacts[:, :2], "from the take"
        self.skids = take.meta.get("skids", [])
        self.skid = skids.mask(self.skids, take.frames)
        self.impacts = sorted({a for s in range(2) for a, _ in rig.spans(self.contacts[:, s]) if a > 0})


def check_slide(c):
    found = []
    for s, side in enumerate(rig.SIDES):
        for x, y in rig.spans(c.contacts[:, s]):
            for a, b in skids.planted_spans(x, y, c.skid[:, s]):
                found.append((feet.slide(c.soles[s], a, b, c.take.fps, c.belt) * 100, side, a, b))
    note = ""
    if c.skids:
        note = "; skids left out: " + ", ".join(
            f"{e['foot']} {e['frames'][0]}-{e['frames'][1]} ({e.get('source', 'declared')})" for e in c.skids)
    if not found:
        return unknown("no planted foot contact of two frames or more" + note)
    worst = max(found)
    over = sum(v[0] > SLIDE_CM for v in found)
    return verdict(worst[0], SLIDE_CM, f"{len(found)} contacts ({c.contact_source}), {over} over; "
                                       f"worst {worst[1]} foot frames {worst[2]}-{worst[3]}" + note)


def check_ground(c):
    lows = np.stack([p[..., 1].min(1) for p in c.soles], axis=1)
    depth = max(0.0, float(-lows.min()) * 100)
    t, s = np.unravel_index(lows.argmin(), lows.shape)
    return verdict(depth, UNDER_CM, f"lowest: {rig.SIDES[s]} foot frame {t}; "
                                    f"{int((lows.min(1) < -UNDER_CM / 100).sum())} frames under")


def check_pop(c):
    Q, fps = c.Q, c.take.fps
    if len(Q) < 2:
        return unknown("one frame")
    step = rig.angle_between(Q[1:], Q[:-1]) * fps / 30
    t, j = np.unravel_index(step.argmax(), step.shape)
    return verdict(step.max(), POP_DEG, f"{c.take.names[j]} frames {t}-{t + 1}")


def jitter(Q, joints, fps, impacts=(), loop=False):
    """(share of angular-velocity energy above 8 Hz, its RMS in deg/frame, frames used)."""
    q = Q[:-1] if loop else Q
    nxt = np.roll(q, -1, axis=0) if loop else Q[1:]
    base = q if loop else Q[:-1]
    w = np.stack([np.degrees((Rotation.from_quat(base[:, j]).inv() * Rotation.from_quat(nxt[:, j])).as_rotvec())
                  for j in joints], axis=1)
    N = len(w)
    if loop:
        spec = np.fft.rfft(w, axis=0)
        spec[np.fft.rfftfreq(N, 1 / fps) <= JITTER_HZ] = 0
        high = np.fft.irfft(spec, N, axis=0)
    else:
        sos = butter(6, JITTER_HZ, "highpass", fs=fps, output="sos")
        high = sosfiltfilt(sos, w, axis=0, padlen=min(N - 1, 20))
    use = np.ones(N, bool)
    for f in impacts:
        use[max(f - 3, 0):f + 3] = False
    if use.sum() < 8:
        return None, None, int(use.sum())
    total = float((w[use] ** 2).sum())
    energy = float((high[use] ** 2).sum())
    return (energy / total if total else 0.0), float(np.sqrt((high[use] ** 2).sum(2).mean())), int(use.sum())


def check_jitter(c):
    """Upper body and legs apart, each against the worst approved captured gait."""
    take = c.take
    if take.fps <= 2 * JITTER_HZ or take.frames < 16:
        return unknown("needs 16 frames or more and more than 16 fps")
    legs = [c.roles[f"{s}_{r}"] for s in rig.SIDES for r in ("thigh", "shin", "foot")]
    toes = {c.roles[f"{s}_toe"] for s in rig.SIDES}
    upper = [j for j in c.roles.major(take) if j not in legs and j not in toes]
    loop = bool(take.meta.get("loop"))
    # a short cycle has no frames to spare: the approved gaits were measured with their impacts
    impacts = () if loop else c.impacts
    values, notes, ok = [], [], True
    for label, joints, limit in (("upper body", upper, JITTER_UPPER), ("legs", legs, JITTER_LEGS)):
        share, rms, used = jitter(c.Q, joints, take.fps, impacts, loop)
        if share is None:
            return unknown(f"only {used} frames outside impacts")
        ok &= share <= limit or rms <= JITTER_FLOOR
        values.append(share)
        notes.append(f"{label} {share:.3f} (limit {limit}), {rms:.2f} deg/frame RMS")
    return item("pass" if ok else "fail", round(values[0], 4), JITTER_UPPER,
                "; ".join(notes) + f"; {used} frames")


def check_joints(c, glb=None, clip=None, skeleton=None):
    """Limits readable from the take, plus wren_motion_check on the given .glb or a temporary export."""
    take, roles, Q = c.take, c.roles, c.Q
    bad, seen = [], []

    def test(label, values, limit):
        seen.append(label)
        if values.max() > limit:
            bad.append(f"{label} {values.max():.0f} > {limit:.0f} (frame {int(values.argmax())})")

    for side in rig.SIDES:
        for kind, (up, low, end, _) in filters.BENDS.items():
            if all(f"{side}_{r}" in roles for r in (up, low, end)):
                flex, off = filters.hinge_angles(Q, take.rest_pos, roles, side, kind)
                test(f"{side}_{kind} backwards", -flex, 10)
                test(f"{side}_{kind} off hinge", np.abs(off), 25)
                test(f"{side}_{kind} flex", flex, 150)
        if f"{side}_hand" in roles and f"{side}_palm" in roles:
            hand, fore = roles[f"{side}_hand"], roles[f"{side}_forearm"]
            along = take.rest_pos[roles[f"{side}_palm"]] - take.rest_pos[hand]
            along /= np.linalg.norm(along)
            d = Rotation.from_quat(Q[:, hand]).apply(along)
            test(f"{side}_wrist bend", np.degrees(np.arccos(np.clip(d @ along, -1, 1))), 65)
            axis = take.rest_pos[hand] - take.rest_pos[fore]
            axis /= np.linalg.norm(axis)
            for label, j, limit in ((f"{side}_forearm twist", fore, 60), (f"{side}_wrist twist", hand, 50)):
                q = Q[:, j]
                twist = 2 * np.degrees(np.arctan2(q[:, :3] @ axis, q[:, 3]))
                test(label, np.abs((twist + 180) % 360 - 180), limit)
    bone = take.parents >= 0
    bone[roles["pelvis"]] = False  # the root-to-pelvis offset is motion, not a bone
    rest = np.linalg.norm(take.rest_pos[bone] - take.rest_pos[take.parents[bone]], axis=1)
    now = np.linalg.norm(take.pos[:, bone] - take.pos[:, take.parents[bone]], axis=2)
    test("bone stretch %", (np.abs(now[:, rest > 0.02] / rest[rest > 0.02] - 1) * 100).max(1), 1)
    if glb:
        return _audit(glb, clip, bad)
    with tempfile.TemporaryDirectory() as folder:
        out = str(Path(folder) / "take.glb")
        name = clip or take.meta.get("clip") or "take"
        reason = _temporary_glb(take, skeleton, out, name)
        if not reason:
            return _audit(out, name, bad)
    if bad:
        return item("fail", len(bad), 0, "; ".join(bad))
    return item("not-measurable", 0, 0, f"{len(seen)} limits of the take are within range, but "
                                         f"wren_motion_check.py was not run: {reason}")


def _temporary_glb(take, skeleton, out, name):
    """Export the take for the audit; returns why it cannot be done, or ""."""
    if "DEF-hips" not in take.names:
        return "it only reads the Wren skeleton (give --glb of the exported clip otherwise)"
    skeleton = skeleton or take.meta.get("skeleton")
    if not skeleton:
        return "the take names no skeleton: give --skeleton or --glb"
    path = Path(skeleton) if Path(skeleton).exists() else REPO / skeleton
    try:
        export_glb(take, str(path), out, name)
    except (OSError, ValueError, KeyError) as error:
        return f"export on {skeleton} failed: {error}"
    return ""


def _audit(glb, clip, bad):
    """Run tools/audit/wren_motion_check.py and merge its verdict with the limits read from the take."""
    audit = REPO / "tools" / "audit" / "wren_motion_check.py"
    run = subprocess.run([sys.executable, str(audit), glb, *([clip] if clip else [])],
                         capture_output=True, text=True)
    lines = [l.strip() for l in run.stdout.strip().splitlines()]
    ran = run.returncode == 0 and any(l.startswith(("ok", "FAIL")) for l in lines)
    if not ran and not bad:
        return item("not-measurable", 0, 0, f"the audit did not run: {(run.stderr.strip().splitlines() or lines or ['no clip'])[-1]}")
    ok = ran and not any(l.startswith("FAIL") for l in lines)
    return item("pass" if ok and not bad else "fail", len(bad), 0, "; ".join(bad + lines))


def fit_camera(points, pixels, size):
    """Static pinhole camera (rotation, translation, focal) from 3D points and their pixels."""
    centre = np.array(size, float) / 2

    def project(p, x):
        cam = Rotation.from_rotvec(p[:3]).apply(x) + p[3:6]
        return p[6] * cam[:, :2] / np.maximum(cam[:, 2:], 0.1) + centre

    best = None
    flip = Rotation.from_euler("x", 180, degrees=True)  # take: y up; image: y down
    height = max(np.ptp(pixels[:, 1]), 1.0)
    for yaw in range(0, 360, 45):
        r = flip * Rotation.from_euler("y", yaw, degrees=True)
        focal = 1.3 * max(size)
        dist = focal * max(np.ptp(points[:, 1]), 0.5) / height
        mid = (pixels.mean(0) - centre) * dist / focal
        start = np.r_[r.as_rotvec(), np.array([*mid, dist]) - r.apply(points.mean(0)), focal]
        sol = least_squares(lambda p: (project(p, points) - pixels).ravel(), start, loss="soft_l1",
                            f_scale=8.0, x_scale=[1, 1, 1, 1, 1, 1, 500], max_nfev=60)
        if best is None or sol.cost < best.cost:
            best = sol
    error = np.median(np.linalg.norm(project(best.x, points) - pixels, axis=1))
    return (lambda x: project(best.x, x)), float(error)


def check_similarity(c, kp2d):
    if not kp2d:
        return unknown("no --kp2d file from the 2D reader")
    take, roles = c.take, c.roles
    kp, vis, size = rig.load_kp2d(kp2d, take, roles)
    warp = take.meta.get("clean", {}).get("warp")
    source = np.round(warp).astype(int) if warp else np.arange(take.frames)
    frames = np.flatnonzero(source < len(kp))
    if len(frames) < 0.8 * take.frames:
        return unknown(f"the 2D file has {len(kp)} frames, the take needs {int(source.max()) + 1}")
    shared = [j for j in roles.major(take) if np.isfinite(vis[:, j]).any()]
    X, U = [], []
    for t in frames[::max(1, len(frames) // 60)]:
        for j in shared:
            if vis[source[t], j] >= UNSEEN and np.isfinite(kp[source[t], j]).all():
                X.append(take.pos[t, j])
                U.append(kp[source[t], j])
    if len(X) < 40:
        return unknown(f"only {len(X)} visible keypoints")
    project, error = fit_camera(np.array(X), np.array(U), size)
    height = np.percentile(np.array(U)[:, 1], 98) - np.percentile(np.array(U)[:, 1], 2)
    if error > 0.08 * height:
        return unknown(f"no static camera explains the 2D points (median error {error:.0f} px)")
    per, coverage, unseen = {}, {}, []
    for a, b in SEGMENTS:
        if a not in roles or b not in roles or not {roles[a], roles[b]} <= set(shared):
            unseen.append(a)
            continue
        ja, jb = roles[a], roles[b]
        v = project(take.pos[frames, jb]) - project(take.pos[frames, ja])
        u = kp[source[frames], jb] - kp[source[frames], ja]
        ok = (vis[source[frames], ja] >= UNSEEN) & (vis[source[frames], jb] >= UNSEEN)
        length = np.linalg.norm(take.rest_pos[jb] - take.rest_pos[ja])
        scale = height / max(np.ptp(take.rest_pos[:, 1]), 0.5)
        # a limb pointing at the camera has no readable direction
        ok &= (np.linalg.norm(v, axis=1) > 0.35 * length * scale) & (np.linalg.norm(u, axis=1) > 0.25 * length * scale)
        coverage[a] = int(ok.sum())
        if ok.sum() < 3:
            unseen.append(a)
            continue
        cos = (v[ok] * u[ok]).sum(1) / np.linalg.norm(v[ok], axis=1) / np.linalg.norm(u[ok], axis=1)
        per[a] = np.degrees(np.arccos(np.clip(cos, -1, 1)))
    if len(per) < 4:
        return unknown(f"fewer than four limb segments readable (skipped: {unseen})")
    mean = float(np.concatenate(list(per.values())).mean())
    return verdict(mean, SIMILAR_DEG, f"camera fitted to the points (median {error:.0f} px); per segment "
                   + ", ".join(f"{k} {v.mean():.0f} ({coverage[k]}f)" for k, v in per.items())
                   + (f"; skipped as hidden: {', '.join(unseen)}" if unseen else ""))


def check_timing(c, source, keys):
    """Each key pose of the source must be found at its expected clip frame."""
    if not source or not keys:
        return unknown("needs --source (the take before cleanup) and --keys source:clip")
    ref = source if isinstance(source, Motion) else Motion.load(source)
    joints = [j for j in c.roles.major(c.take) if c.take.names[j] in ref.names]
    Qs, _ = rig.to_local(ref)
    offsets, blind = [], []
    for s, clip in keys:
        lo, hi = max(clip - 8, 0), min(clip + 9, c.take.frames)
        if not (0 <= s < ref.frames and lo < hi):
            return unknown(f"key {s}:{clip} is outside the takes")
        want = Qs[s, [ref.names.index(c.take.names[j]) for j in joints]]
        dist = np.sqrt((rig.angle_between(c.Q[lo:hi][:, joints], want[None]) ** 2).mean(1))
        if np.ptp(dist) < 2.0:
            blind.append(s)
            continue
        offsets.append((lo + int(dist.argmin()) - clip, s, clip))
    if not offsets or blind:
        return unknown(f"pose does not change enough to date the keys {blind}")
    worst = max(offsets, key=lambda o: abs(o[0]))
    return verdict(abs(worst[0]), TIMING_FRAMES, f"{len(offsets)} keys; worst {worst[1]}:{worst[2]} off by {worst[0]:+d}")


def check_balance(c):
    still = feet.still_frames(c.take.pos, c.roles.major(c.take), c.take.fps) & c.contacts.any(1)
    if not still.any():
        return unknown("no still stretch with a foot down (nothing to weigh)")
    com = feet.center_of_mass(c.take.pos, c.roles)
    worst, at = 0.0, int(np.flatnonzero(still)[0])
    for t in np.flatnonzero(still):
        sole = np.concatenate([c.soles[s][t][:, [0, 2]] for s in range(2) if c.contacts[t, s]])
        dist = feet.outside_support(com[t, [0, 2]], sole)[0] * 100
        if dist > worst:
            worst, at = dist, t
    return verdict(worst, BALANCE_CM, f"{int(still.sum())} still frames; worst frame {at}")


def check_grip(c, source=None):
    """Palms against their targets on the held frames; an old report-only take needs --source."""
    reported = grips.reports(c.take)
    missed = [f"{g['hand']} {g['frames'][0]}-{g['frames'][1]}: {g['palm_error_cm_max']} cm"
              for g in reported if not g.get("ok", True)]
    if missed:
        return item("fail", max(g["palm_error_cm_max"] for g in reported), GRIP_CM,
                    f"the retargeter could not reach: {'; '.join(missed)}")
    try:
        wanted = grips.targets(c.take, c.roles)
        if wanted is None and reported and source is not None:
            ref = source if isinstance(source, Motion) else Motion.load(source)
            warp = c.take.meta.get("clean", {}).get("warp") or np.arange(c.take.frames)
            found = grips.retime(grips.capture(ref, rig.Roles(ref)), warp)
            D = rig.matrices(c.take.rot)
            wanted = {}
            for g in found:  # anchors are joints of the source: find them by name in this take
                anchor = None if g["anchor"] is None else c.take.names.index(ref.names[g["anchor"]])
                goal = g["local"] if anchor is None else c.take.pos[:, anchor] + np.einsum(
                    "tab,tb->ta", D[:, anchor], g["local"])
                wanted.setdefault(g["side"], np.full((c.take.frames, 3), np.nan))[g["held"]] = goal[g["held"]]
    except ValueError as error:
        return unknown(str(error))
    if not wanted:
        return unknown("the retargeter's grip report has no targets: give --source (the take before cleanup)"
                       if reported else "the take carries no grip points (meta['grips'])")
    errors = grips.errors(c.take.pos, c.roles, wanted)
    if not errors:
        return unknown("no frame is held")
    return verdict(max(errors.values()), GRIP_CM, "worst per hand " + ", ".join(f"{s} {v} cm" for s, v in errors.items()))


def check_honesty(c, kp2d):
    """Unseen parts must carry low confidence, so nobody takes them for measurements."""
    take = c.take
    low = take.conf < UNSEEN
    listed = sorted({take.names[j] for j in np.flatnonzero(low.any(0))})
    if kp2d:
        _, vis, _ = rig.load_kp2d(kp2d, take, c.roles)
        warp = take.meta.get("clean", {}).get("warp")
        source = np.round(warp).astype(int) if warp else np.arange(take.frames)
        frames = np.flatnonzero(source < len(vis))
        unseen = (vis[source[frames]] < UNSEEN) & ~low[frames]
        cheat = {take.names[j]: int(unseen[:, j].sum()) for j in c.roles.major(take) if unseen[:, j].any()}
        return item("fail" if cheat else "pass", sum(cheat.values()), 0,
                    f"unseen but marked as measured (joint: frames) {cheat}" if cheat
                    else f"{int(low.sum())} joint-frames declared unseen: {listed}")
    if low.any():
        return item("pass", 0, 0, f"{int(low.sum())} joint-frames declared unseen: {listed}")
    return unknown("every joint claims full confidence and there is no 2D file to check it "
                   + str(take.meta.get("note", "")))


def run(take, kp2d=None, source=None, keys=(), glb=None, clip=None, mapping=None, contacts=None,
        skeleton=None):
    """Return {"verdict": "PASS"|"FAIL"|"INCOMPLETE", "items": {name: item}}."""
    take.validate()
    c = Context(take, mapping, contacts)
    items = {"1_feet_still": check_slide(c), "2_ground": check_ground(c), "3_pops": check_pop(c),
             "4_jitter": check_jitter(c), "5_joints": check_joints(c, glb, clip, skeleton),
             "6_similarity": check_similarity(c, kp2d), "7_timing": check_timing(c, source, keys),
             "8_weight": check_balance(c), "9_grip": check_grip(c, source), "10_honesty": check_honesty(c, kp2d)}
    states = [i["status"] for i in items.values()]
    overall = "FAIL" if "fail" in states else "INCOMPLETE" if "not-measurable" in states else "PASS"
    return {"verdict": overall, "frames": take.frames, "items": items}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m tools.mocap.studio.clean.gate", description=__doc__)
    ap.add_argument("take")
    ap.add_argument("--kp2d")
    ap.add_argument("--json")
    ap.add_argument("--source", help="take before cleanup, for the timing check")
    ap.add_argument("--keys", default="", help="source:clip[,source:clip...]")
    ap.add_argument("--glb", help="exported clip, to run tools/audit/wren_motion_check.py")
    ap.add_argument("--clip", help="clip name (decides whether the audit applies the gait limits)")
    ap.add_argument("--skeleton", help=".glb to export the take on for the audit (default: the take's own)")
    ap.add_argument("--skid", type=skids.parse, default=[], help="intentional skids, foot:first:last[,...]")
    ap.add_argument("--map")
    ap.add_argument("--loop", action="store_true", help="the take is one cycle")
    ap.add_argument("--in-place", action="store_true", help="cycle on the spot: feet are judged on a moving ground")
    ap.add_argument("--contacts-from", help="take whose contacts are used (before/after comparisons)")
    a = ap.parse_args(argv)
    keys = [tuple(int(v) for v in k.split(":")) for k in a.keys.split(",") if k]
    contacts = Motion.load(a.contacts_from).contacts if a.contacts_from else None
    take = Motion.load(a.take)
    take.meta.update({k: True for k, on in (("loop", a.loop), ("in_place", a.in_place)) if on})
    if a.skid:
        take.meta["skids"] = take.meta.get("skids", []) + a.skid
    take.meta.setdefault("clip", a.clip or Path(a.take).stem)
    report = run(take, a.kp2d, a.source, keys, a.glb, a.clip, a.map, contacts, a.skeleton)
    for name, i in report["items"].items():
        value = "" if i["value"] is None else f" {i['value']} (limit {i['limit']})"
        print(f"{i['status']:15s} {name:13s}{value}  {i['detail']}")
    print(report["verdict"])
    if a.json:
        Path(a.json).write_text(json.dumps(report, indent=2), encoding="utf-8")
    return {"PASS": 0, "FAIL": 1, "INCOMPLETE": 2}[report["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
