"""python -m tools.mocap.studio.clean <in.npz> <out.npz> [options]"""
import argparse
import json

from ..motion import Motion, check_target
from .pipeline import Options, apply_visibility, clean
from .skid import parse as parse_skids


def pairs(text):
    """"12:10,30:26" -> ((12, 10), (30, 26)): source frame : clip frame."""
    return tuple(tuple(int(v) for v in item.split(":")) for item in text.split(",") if item)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m tools.mocap.studio.clean", description=__doc__)
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--loop", action="store_true", help="the take is one cycle (last frame = first)")
    ap.add_argument("--in-place", action="store_true", help="cycle on the spot: the ground moves")
    ap.add_argument("--keys", type=pairs, default=(), help="time warp, source:clip[,source:clip...]")
    ap.add_argument("--keyposes", default="", help="frames to protect from smoothing, comma separated")
    ap.add_argument("--kp2d", help="2D reader file: unseen joints lose confidence")
    ap.add_argument("--skid", type=parse_skids, default=[], help="intentional skids, foot:first:last[,...], foot l or r")
    ap.add_argument("--no-auto-skid", action="store_true", help="lock every contact that is not declared")
    ap.add_argument("--no-grip", action="store_true", help="do not move hands back onto meta['grips']")
    ap.add_argument("--fill-below", type=float, default=0.3)
    ap.add_argument("--map", help="preset (soma, wren) or JSON file role:joint")
    for name in ("dejitter", "despike", "limits", "ground", "feet", "balance"):
        ap.add_argument(f"--no-{name}", action="store_true")
    a = ap.parse_args(argv)
    check_target(a.output)  # before the work, not after it
    take = Motion.load(a.input)
    if a.keyposes:
        take.keyposes = __import__("numpy").array([int(v) for v in a.keyposes.split(",")])
    if a.kp2d:
        take = apply_visibility(take, a.kp2d, a.map)
    opt = Options(loop=a.loop, in_place=a.in_place, keys=a.keys, fill_below=a.fill_below, mapping=a.map,
                  skids=tuple(a.skid), auto_skid=not a.no_auto_skid, grip=not a.no_grip,
                  **{n: not getattr(a, f"no_{n}") for n in ("dejitter", "despike", "limits", "ground", "feet", "balance")})
    out = clean(take, opt)
    out.save(a.output)
    report = dict(out.meta["clean"])
    report.pop("warp", None)
    report["filled"] = len(report["filled"])
    print(json.dumps(report))


if __name__ == "__main__":
    main()
