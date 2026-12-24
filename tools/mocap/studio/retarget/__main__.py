"""Command line. See README.md.

python -m tools.mocap.studio.retarget capture.npz skeleton.glb rig.npz [options]
python -m tools.mocap.studio.retarget export rig.npz skeleton.glb out.glb [--name N] [--keep]
python -m tools.mocap.studio.retarget import clip.glb rig.npz [--clip NAME]
python -m tools.mocap.studio.retarget phases rig.npz skeleton.glb out_dir --kind jump|roll|brake|walk|jog|sprint
python -m tools.mocap.studio.retarget body rig.npz skeleton.glb out.npz
"""
import argparse
import json
import sys
from pathlib import Path

from ..motion import Motion, check_target
from . import body, constraints, metrics, phases
from .clip import export_clips, export_glb, import_glb
from .rig import load_rig
from .solve import retarget


def main(argv: list[str]) -> None:
    command = argv[0] if argv and argv[0] in ("export", "import", "phases", "body") else "retarget"
    args = argv[1:] if command != "retarget" else argv
    p = argparse.ArgumentParser(prog=f"python -m tools.mocap.studio.retarget {command}")
    if command == "export":
        for a in ("rig", "skeleton", "out"):
            p.add_argument(a)
        p.add_argument("--name", default="", help="animation name (default: file name)")
        p.add_argument("--keep", action="store_true", help="keep the skeleton's other animations")
        o = p.parse_args(args)
        info = export_glb(Motion.load(o.rig), o.skeleton, o.out, o.name, o.keep)
        print(json.dumps({k: info[k] for k in ("name", "frames", "duration")}))
    elif command == "import":
        p.add_argument("glb")
        p.add_argument("out")
        p.add_argument("--clip", default="")
        p.add_argument("--profile")
        o = p.parse_args(args)
        take = import_glb(o.glb, o.clip, profile=o.profile)
        take.save(o.out)
        print(json.dumps({"frames": take.frames, "clip": take.meta["clip"]}))
    elif command == "phases":
        for a in ("rig", "skeleton", "out_dir"):
            p.add_argument(a)
        p.add_argument("--kind", required=True, choices=phases.KINDS)
        p.add_argument("--knots", default="", help="source:clip frame pairs (own pace)")
        p.add_argument("--frames", type=int, default=0, help="clip length for roll and brake")
        p.add_argument("--takeoff", type=int)
        p.add_argument("--landing", type=int)
        p.add_argument("--no-body", action="store_true", help="skip the body and ground correction")
        p.add_argument("--keep", action="store_true", help="keep the skeleton's other animations in the .glb")
        p.add_argument("--profile")
        o = p.parse_args(args)
        rig = load_rig(o.skeleton, o.profile)
        clips = phases.cut(Motion.load(o.rig), rig, o.kind, phases.parse_knots(o.knots) if o.knots else None,
                           o.frames, o.takeoff, o.landing, not o.no_body)
        out = Path(o.out_dir)
        check_target(out)
        out.mkdir(parents=True, exist_ok=True)
        for name, clip in clips.items():
            clip.save(str(out / f"{name}.npz"))
        export_clips(clips, o.skeleton, str(out / f"{o.kind}.glb"), o.keep)
        print(json.dumps({n: {"frames": c.frames, **{k: c.meta[k] for k in ("body", "cycle") if k in c.meta}}
                          for n, c in clips.items()}))
    elif command == "body":
        for a in ("rig", "skeleton", "out"):
            p.add_argument(a)
        p.add_argument("--profile")
        p.add_argument("--allowed", type=float, default=0.015, help="metres clothes may sink in")
        o = p.parse_args(args)
        rig = load_rig(o.skeleton, o.profile)
        take = body.fix(Motion.load(o.rig), rig, allowed=o.allowed)
        take.save(o.out)
        print(json.dumps(take.meta["body"]))
    else:
        for a in ("capture", "skeleton", "out"):
            p.add_argument(a)
        p.add_argument("--profile", help="JSON rig profile")
        p.add_argument("--constraints", help="JSON grips and contacts")
        p.add_argument("--in-place", action="store_true", help="remove the ground path (game loops)")
        p.add_argument("--gait", action="store_true", help="walk, jog or run: wrists in line with the forearms")
        p.add_argument("--no-body", action="store_true", help="skip the body and ground correction")
        p.add_argument("--smooth", type=float, default=0.8, help="low-pass of the capture, in frames")
        o = p.parse_args(args)
        src = Motion.load(o.capture)
        rig = load_rig(o.skeleton, o.profile)
        take = retarget(src, rig, constraints.load(o.constraints) if o.constraints else None,
                        o.in_place, o.smooth, o.gait)
        if not o.no_body:
            take = body.fix(take, rig)
        report = metrics.measure(take, rig, src)
        take.meta["metrics"] = report
        take.save(o.out)
        print(json.dumps({"profile": rig.profile, **{k: take.meta[k] for k in (
            "scale", "height_scale", "travel_m", "pelvis_drop_cm_max", "ankle_unreached_cm_max",
            "pops_smoothed", "grip_report")},
                          **({"body": take.meta["body"]} if not o.no_body else {}), **report}))


try:
    main(sys.argv[1:])
except (ValueError, FileNotFoundError) as error:
    sys.exit(f"error: {error}")
