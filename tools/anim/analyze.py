"""Per-step summary of a wren_motion_lab record: foot slide and pose jumps."""
import json, math, sys

records = json.load(open(sys.argv[1]))
steps = {}
prev = None
for r in records:
    s = steps.setdefault(r["step"], {"slide": [], "jumps": [], "sink": []})
    if "jump_deg" in r:
        s["jumps"].append((r["jump_deg"], r["jump_bone"]))
    if prev and prev["step"] == r["step"] and r["floor"] and prev["floor"]:
        # Stance foot: the lower one, when it is near the ground.
        i = 0 if r["feet"][0][1] < r["feet"][1][1] else 1
        height = r["feet"][i][1] - r["body_y"]
        if height < 0.12:
            a, b = prev["feet"][i], r["feet"][i]
            s["slide"].append(math.hypot(b[0] - a[0], b[2] - a[2]) * 60)
    prev = r
for name, s in steps.items():
    slide = sorted(s["slide"])[len(s["slide"]) // 2] if s["slide"] else 0.0
    jumps = sorted(s["jumps"], reverse=True)
    peak = jumps[0] if jumps else (0, "")
    snaps = sum(1 for j, _ in jumps if j > 18)
    print(f"{name:18s} slide {slide:4.2f} m/s  peak {peak[0]:5.1f} deg/tick {peak[1]:16s} snaps>18: {snaps}")
