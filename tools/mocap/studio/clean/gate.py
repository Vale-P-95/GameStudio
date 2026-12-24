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

from ..motion import Motion, check_target
from ..retarget.clip import export_glb
from . import feet, filters, grips, mesh, rig
from . import skid as skids

# Thresholds (see QUALITA.md for where they come from).
SLIDE_CM = 2.0
STILL = 0.5  # m/s: under this a foot on the floor is surely planted (same as from_gem)
UNDER_CM = 1.0
BODY_UNDER_CM = 2.0  # hands and the rest of the body: skin, hair and cloth give more than a sole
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

    def __init__(self, take, mapping=None, contacts=None, skeleton=None):
        self.take = take
        self.roles = rig.Roles(take, mapping)
        self.skeleton = skeleton or take.meta.get("skeleton")
        D = rig.matrices(take.rot)
        self.soles = [rig.sole_positions(D, take.pos, p) for p in mesh.soles(take, self.roles, self.skeleton)]
        self.Q, self.off = rig.to_local(take)
        self.belt = feet.belt_velocity(self.soles, take.fps) if take.meta.get("in_place") else np.zeros(2)
        # support: who holds the body (balance, impacts). contacts: what item 1 judges.
        if contacts is not None:
            self.contacts = self.support = self.certain = contacts[:, :2]
            self.contact_source = "given"
        else:
            # lenient on speed: a sliding foot must still count as a supporting foot
            seen = feet.detect(self.soles, take.fps, self.belt, on_speed=1.0, off_speed=1.6)
            declared = take.contacts[:, :2]
            self.contacts = declared | seen
            # surely planted: declared, or all but still. The rest of `seen` can be a touchdown or a step.
            self.certain = declared | feet.detect(self.soles, take.fps, self.belt, on_speed=STILL, off_speed=STILL)
            self.support = declared if declared.any() else seen
            self.contact_source = "from the take and the gate" if declared.any() else "detected by the gate"
        # only a declared skid is exempt: an automatic one is reported and judged like any contact
        self.skids = take.meta.get("skids", [])
        self.declared = [e for e in self.skids if e.get("source") != "auto"]
        self.skid = skids.mask(self.declared, take.frames)
        self.impacts = sorted({a for s in range(2) for a, _ in rig.spans(self.support[:, s]) if a > 0})


def check_slide(c):
    def slides(contacts):
        return [(feet.slide(c.soles[s], a, b, c.take.fps, c.belt) * 100, side, a, b)
                for s, side in enumerate(rig.SIDES) for x, y in rig.spans(contacts[:, s])
                for a, b in skids.planted_spans(x, y, c.skid[:, s])]

    found, sure = slides(c.contacts), slides(c.certain)
    note = ""
    listed = lambda entries: ", ".join(f"{e['foot']} {e['frames'][0]}-{e['frames'][1]}" for e in entries)  # noqa: E731
    if c.declared:
        note += f"; declared skids left out: {listed(c.declared)}"
    automatic = [e for e in c.skids if e.get("source") == "auto"]
    if automatic:
        note += f"; automatic skids, still judged (declare them to exempt them): {listed(automatic)}"
    if not found:
        return unknown("no planted foot contact of two frames or more" + note)
    worst = max(sure or found)
    over = sum(v[0] > SLIDE_CM for v in sure or found)
    detail = (f"{len(found)} contacts ({c.contact_source}), {over} over; "
              f"worst {worst[1]} foot frames {worst[2]}-{worst[3]}" + note)
    doubtful = [v for v in found if v[0] > SLIDE_CM]
    if doubtful and not (sure and worst[0] > SLIDE_CM):
        where = ", ".join(f"{v[1]} foot frames {v[2]}-{v[3]} ({v[0]:.1f} cm)" for v in doubtful)
        return unknown(f"LOOK AT IT: the foot moves near the floor without being surely planted: {where}; " + detail)
    return verdict(worst[0], SLIDE_CM, detail)


def check_ground(c):
    """The boots (bone soles and mesh), then hands and the rest of the body (mesh, else bones)."""
    lows = np.stack([p[..., 1].min(1) for p in c.soles], axis=1)
    skinned = mesh.lowest(c.take, c.roles, c.skeleton)
    what = "bones only: no skinned mesh"
    if skinned is not None:
        bones = [rig.sole_positions(rig.matrices(c.take.rot), c.take.pos, rig.soles(c.take, c.roles, s))[..., 1].min(1)
                 for s in rig.SIDES]
        lows = np.minimum(skinned, np.stack(bones, axis=1))
        what = f"boot mesh (deepest {max(0.0, float(-skinned.min()) * 100):.1f} cm)"
    boots = max(0.0, float(-lows.min()) * 100)
    t, s = np.unravel_index(lows.argmin(), lows.shape)

    skin = mesh.body_depth(c.take, c.roles, c.skeleton)
    if skin is None:
        take = c.take
        feet_joints = set()
        for side in rig.SIDES:
            foot = c.roles[f"{side}_foot"]
            feet_joints |= {foot} | rig.descendants(take.parents, foot)
        others = np.array([j for j in range(len(take.names)) if j not in feet_joints], int)
        under = np.minimum(take.rest_pos[others, 1], 0.0) - take.pos[:, others, 1]
        depth, joint = under.max(1, initial=0.0), others[under.argmax(1)]
        kind = "bones"
    else:
        (depth, joint), kind = skin, "mesh"
    at = int(depth.argmax())
    body = max(0.0, float(depth[at]) * 100)
    detail = (f"lowest: {rig.SIDES[s]} foot frame {t}; {int((lows.min(1) < -UNDER_CM / 100).sum())} frames under; "
              f"{what}; hands and body ({kind}, limit {BODY_UNDER_CM} cm): {body:.1f} cm"
              + (f" at {c.take.names[joint[at]]} frame {at}, "
                 f"{int((depth > BODY_UNDER_CM / 100).sum())} frames under" if body else ""))
    value, limit = max(((boots, UNDER_CM), (body, BODY_UNDER_CM)), key=lambda v: v[0] / v[1])
    return verdict(value, limit, detail)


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
    def scale(x):  # pixels per metre at each point
        z = (Rotation.from_rotvec(best.x[:3]).apply(x) + best.x[3:6])[:, 2]
        return best.x[6] / np.maximum(z, 0.1)

    return (lambda x: project(best.x, x)), float(error), scale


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
    X, U, J, asked = [], [], [], 0
    for t in frames[::max(1, len(frames) // 60)]:
        for j in shared:
            asked += 1
            if vis[source[t], j] >= UNSEEN and np.isfinite(kp[source[t], j]).all():
                X.append(take.pos[t, j])
                U.append(kp[source[t], j])
                J.append(j)
    if len(X) < 40:
        return unknown(f"only {len(X)} visible keypoints")
    project, error, pixels_per_metre = fit_camera(np.array(X), np.array(U), size)
    height = np.percentile(np.array(U)[:, 1], 98) - np.percentile(np.array(U)[:, 1], 2)
    if error > 0.08 * height:
        why = (f"no static camera explains the 2D points (median error {error:.0f} px, "
               f"limit {0.08 * height:.0f} px)")
        if take.meta.get("camera_moved"):
            return unknown(why + ": the video camera moves")
        if len(X) < 0.5 * asked:
            return unknown(why + f": only {len(X)} of {asked} 2D points visible")
        return item("fail", limit=SIMILAR_DEG,
                    detail=why + f" although {len(X)} of {asked} 2D points are visible: the pose does not match the video")
    per, coverage, unseen, unread, views = {}, {}, [], [], {}
    for a, b in SEGMENTS:
        if a not in roles or b not in roles or not {roles[a], roles[b]} <= set(shared):
            unseen.append(a)
            continue
        ja, jb = roles[a], roles[b]
        # A limb is judged by a camera fitted without it: a camera fitted on its own points can turn
        # until a wrong limb looks right (an arm at the lens read as one held sideways).
        upper = roles[a.split("_")[0] + ("_upper_arm" if a.endswith("arm") or a.endswith("hand") else "_thigh")]
        others = ~np.isin(J, list(rig.descendants(take.parents, upper)))
        if upper not in views:
            views[upper] = (fit_camera(np.array(X)[others], np.array(U)[others], size)
                            if others.sum() >= 20 else (project, error, pixels_per_metre))
        view, _, per_metre = views[upper]
        v = view(take.pos[frames, jb]) - view(take.pos[frames, ja])
        u = kp[source[frames], jb] - kp[source[frames], ja]
        ok = (vis[source[frames], ja] >= UNSEEN) & (vis[source[frames], jb] >= UNSEEN)
        length = np.linalg.norm(take.rest_pos[jb] - take.rest_pos[ja])
        full = length * (per_metre(take.pos[frames, ja]) + per_metre(take.pos[frames, jb])) / 2
        nv, nu = np.linalg.norm(v, axis=1), np.linalg.norm(u, axis=1)
        rv, ru = nv / full, nu / full  # share of the limb's length that shows in the picture
        flat = ok & (rv > 0.35) & (ru > 0.25)  # both directions readable
        # one of the two points at the camera and the other does not: compare the angles out of the picture
        end_on = ok & (((rv <= 0.35) & (ru > 0.35)) | ((ru <= 0.25) & (rv > 0.35)))
        coverage[a] = int((flat | end_on).sum())
        if coverage[a] < 3:
            (unseen if ok.sum() < 3 else unread).append(a)
            continue
        cos = (v[flat] * u[flat]).sum(1) / nv[flat] / nu[flat]
        out = np.abs(np.arccos(np.clip(rv[end_on], 0, 1)) - np.arccos(np.clip(ru[end_on], 0, 1)))
        per[a] = np.degrees(np.r_[np.arccos(np.clip(cos, -1, 1)), out])
    if len(per) < 4:
        return unknown(f"fewer than four limb segments readable (skipped: {unseen + unread})")
    mean = float(np.concatenate(list(per.values())).mean())
    return verdict(mean, SIMILAR_DEG, f"camera fitted to the points (median {error:.0f} px); per segment "
                   + ", ".join(f"{k} {v.mean():.0f} ({coverage[k]}f)" for k, v in per.items())
                   + (f"; skipped as hidden: {', '.join(unseen)}" if unseen else "")
                   + (f"; end-on in both, not read: {', '.join(unread)}" if unread else ""))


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
    still = feet.still_frames(c.take.pos, c.roles.major(c.take), c.take.fps) & c.support.any(1)
    if not still.any():
        return unknown("no still stretch with a foot down (nothing to weigh)")
    com = feet.center_of_mass(c.take.pos, c.roles)
    worst, at = 0.0, int(np.flatnonzero(still)[0])
    for t in np.flatnonzero(still):
        sole = np.concatenate([c.soles[s][t][:, [0, 2]] for s in range(2) if c.support[t, s]])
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


def _overclaimed(take, roles, kp2d, frames):
    """({joint: frames marked as measured although the video did not show it}, joints the 2D file
    covers) over the 2D rows `frames`, which pick the frames of `take` too."""
    _, vis, _ = rig.load_kp2d(kp2d, take, roles)
    rows, conf = vis[frames[1]], take.conf[frames[0]]
    cheat = (rows < UNSEEN) & (conf >= UNSEEN)
    return ({take.names[j]: int(cheat[:, j].sum()) for j in roles.major(take) if cheat[:, j].any()},
            np.isfinite(rows).any(0))


def check_honesty(c, kp2d, claimed=None):
    """Unseen parts must carry low confidence, so nobody takes them for measurements.

    `claimed` is the reading as the reader wrote it, before anything lowered its confidence from
    the 2D file: without it a pipeline that lowers the confidence itself could never fail.
    """
    take = c.take
    low = take.conf < UNSEEN
    declared = f"{int(low.sum())} joint-frames declared unseen: {sorted({take.names[j] for j in np.flatnonzero(low.any(0))})}"
    if not kp2d:
        return unknown("no 2D file to check the confidence against; " + declared + " " + str(take.meta.get("note", "")))
    warp = take.meta.get("clean", {}).get("warp")
    source = np.round(warp).astype(int) if warp else np.arange(take.frames)
    with np.load(kp2d, allow_pickle=False) as data:
        rows = len(data["vis"])
    if source.max() >= rows:
        return unknown(f"the 2D file has {rows} frames, the take needs {int(source.max()) + 1}")
    cheat, covered = _overclaimed(take, c.roles, kp2d, (np.arange(take.frames), source))
    missing = [r for s in rig.SIDES for r in (f"{s}_{n}" for n in ("upper_arm", "forearm", "hand", "thigh", "shin", "foot"))
               if r in c.roles and not covered[c.roles[r]]]
    if claimed is not None:
        if claimed.frames > rows:
            return unknown(f"the 2D file has {rows} frames, the reading {claimed.frames}")
        used = np.unique(np.minimum(source, claimed.frames - 1))
        before, seen = _overclaimed(claimed, rig.Roles(claimed), kp2d, (used, used))
        if not seen.any():
            missing = missing or ["every joint of the reading"]
        for name, n in before.items():
            cheat[name] = max(n, cheat.get(name, 0))
    if cheat:
        return item("fail", sum(cheat.values()), 0, f"unseen but marked as measured (joint: frames) {cheat}")
    if missing:
        return unknown(f"the 2D file has no points for {missing}: joint names do not match")
    return item("pass", 0, 0, declared + ("; checked against the reader's own confidence" if claimed is not None else ""))


def run(take, kp2d=None, source=None, keys=(), glb=None, clip=None, mapping=None, contacts=None,
        skeleton=None, claimed=None):
    """Return {"verdict": "PASS"|"FAIL"|"INCOMPLETE", "items": {name: item}}."""
    take.validate()
    c = Context(take, mapping, contacts, skeleton or take.meta.get("skeleton") or glb)
    items = {"1_feet_still": check_slide(c), "2_ground": check_ground(c), "3_pops": check_pop(c),
             "4_jitter": check_jitter(c), "5_joints": check_joints(c, glb, clip, skeleton),
             "6_similarity": check_similarity(c, kp2d), "7_timing": check_timing(c, source, keys),
             "8_weight": check_balance(c), "9_grip": check_grip(c, source), "10_honesty": check_honesty(c, kp2d, claimed)}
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
    if a.json:
        check_target(a.json, a.take)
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
