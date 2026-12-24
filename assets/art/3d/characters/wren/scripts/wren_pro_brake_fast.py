"""Faster brake-to-idle clips for Wren (100STYLE "Rushed", CC BY 4.0).

Usage: python -I wren_pro_brake_fast.py <dir with Rushed_TR1.bvh> <out.glb>
Runs wren_pro_brake.py (not edited) with other windows, an upright first frame
and elbows that open during the brake.
"""

import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wren_pro_brake.py")
with open(PATH) as handle:
    source = handle.read().rstrip()
assert source.endswith("main()")


def patch(old, new):
    global source
    assert source.count(old) == 1, old
    source = source.replace(old, new)


source = source[: -len("main()")]
# No hunch on entry: cap the trunk lean and level the head from the first frame.
patch("want = [(0.0, measured[0]),", "want = [(0.0, min(measured[0], math.radians(7))),")
patch("* 0.85 * smooth(u / 0.25)", "* 0.85")
# Running elbows relax toward a hanging arm while the body stops.
patch("        # Sink into the legs",
      """        for s in "LR":
            fore = f"DEF-forearm.{s}"
            a = pose.world[fore].translation - pose.world[f"DEF-upper_arm.{s}"].translation
            b = pose.world[f"DEF-hand.{s}"].translation - pose.world[fore].translation
            over = a.angle(b) - curve([(0.0, 1.25), (0.5, 0.8), (1.0, 0.35)], u)
            if over > 0:
                pose.turn(fore, Matrix.Rotation(-over, 3, a.cross(b).normalized()))
        # Sink into the legs""")

code = {"__file__": PATH, "__name__": "brake"}
exec(compile(source, PATH, "exec"), code)
code["CLIPS"] = [
    ("Pro_Brake_Fast", "Rushed_TR1", 2965, 3013, 0.65),
    ("Pro_Brake_Fast_B", "Rushed_TR1", 4230, 4285, 0.65),
]
code["main"]()
