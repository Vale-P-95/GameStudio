#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""The rule: role + measured error -> lightest format and size that still looks the same.

choose.py <work>   reads inventory.json and errors.json of bench.py, prints one line per map and the
totals, writes <work>/choices.json. Only choices that need no shader change; the limits below were
set by looking at the worst crops (confronto.jpg), not taken from a standard.
"""
import json
import sys

BYTES = {"bc1": 0.5, "bc4": 0.5, "bc5": 1.0, "bc7": 1.0}  # per texel
# Godot import settings; a smaller size is process/size_limit.
IMPORT = {
    "bc1": "mode=2 high_quality=false normal_map=2",
    "bc7": "mode=2 high_quality=true normal_map=2",
    "bc5": "mode=2 high_quality=false normal_map=1",
}
BC1_FLIP, BC1_FLIP_P99 = 0.03, 0.07       # grain of BC1 on colours
SMALL_FLIP_P99, SMALL_FINEST = 0.045, 0.02  # a smaller colour map: no blur, nothing in the finest level
SMALL_DEG, SMALL_DEG_P99 = 0.3, 3.0       # a smaller normal map
DATA_RMS, DATA_P99 = 0.02, 0.035           # roughness, metal and AO, full scale = 1
CLOSE = ("/characters/", "/weapons/")     # seen from near: no BC1 on colours, no smaller normals
MIPS = 4 / 3
MB = 1024 * 1024


def fits(option: str, m: dict, e: dict, close: bool) -> bool:
    kind, step = option.split("/")
    small = step != "1"
    if m["role"] in ("colour", "emission"):
        if kind == "bc1" and (close or e["flip"] > BC1_FLIP or e["flip_p99"] > BC1_FLIP_P99):
            return False
        return not small or (e["flip_p99"] <= SMALL_FLIP_P99 and m["finest_share"] <= SMALL_FINEST)
    if m["role"] == "normal":
        # BC1 shows its blocks in the light; two channels are enough, Godot rebuilds the third.
        return kind == "bc5" and (not small or (not close and e["deg"] <= SMALL_DEG and e["deg_p99"] <= SMALL_DEG_P99))
    for c in ("rough", "metal"):
        if e[c] > DATA_RMS or e[c + "_p99"] > DATA_P99:
            return False
    # No exception for AO that looks like baking noise: noise_share gives real pits one texel wide the
    # same score, so it cannot tell what may be thrown away.
    return e["ao"] <= DATA_RMS and e["ao_p99"] <= DATA_P99


def choose(m: dict, errors: dict, close: bool) -> str:
    """The lightest option that fits; at equal weight the first listed. Godot's encoder decides."""
    options = [k[:-6] for k in errors if k.endswith("/godot")]
    options.sort(key=lambda k: BYTES[k.split("/")[0]] / int(k.split("/")[1]) ** 2)
    for option in options:
        if fits(option, m, errors[option + "/godot"], close):
            return option
    return "bc7/1"


def weight(m: dict, option: str) -> float:
    kind, step = option.split("/")
    return m["w"] * m["h"] / int(step) ** 2 * BYTES[kind] * MIPS / MB


def main(work: str) -> None:
    with open(f"{work}/inventory.json") as handle:
        data = json.load(handle)
    with open(f"{work}/errors.json") as handle:
        errors = json.load(handle)
    source = {u["file"].split(".")[0]: u["source"] for u in data["uses"]}
    order = ["colour", "emission", "normal", "packed"]
    total = dict.fromkeys(["raw", "bc7", "ours", "bc1"], 0.0)
    by_role = {r: [0.0, 0.0] for r in order}
    choices = {}
    for m in sorted(data["maps"], key=lambda m: order.index(m["role"])):
        close = any(part in source[m["key"]] for part in CLOSE)
        option = choose(m, errors[m["key"]], close)
        choices[m["key"]] = option
        kind, step = option.split("/")
        full, ours = weight(m, "bc7/1"), weight(m, option)
        total["raw"] += full * 4
        total["bc7"] += full
        total["ours"] += ours
        total["bc1"] += min(ours, weight(m, "bc1/1")) if m["role"] == "colour" else ours
        by_role[m["role"]][0] += full
        by_role[m["role"]][1] += ours
        error = " ".join(f"{k}={v:.3f}" for k, v in errors[m["key"]][option + "/godot"].items() if v)
        limit = "" if step == "1" else f" size_limit={max(m['w'], m['h']) // int(step)}"
        print(f"{m['name'][:36]:37}{m['role']:9}{m['w']:5} -> {kind.upper()} {m['w'] // int(step):4}"
              f" {full:6.2f} -> {ours:5.2f} MB  {error}  [{IMPORT[kind]}{limit}]")
    print()
    for role, (full, ours) in by_role.items():
        print(f"{role:9} all BC7 {full:6.1f} MB, chosen {ours:6.1f} MB")
    print(f"uncompressed RGBA8 {total['raw']:.0f} MB, all BC7 {total['bc7']:.0f} MB, chosen {total['ours']:.0f} MB"
          f" ({100 * (1 - total['ours'] / total['bc7']):.0f}% less than BC7),"
          f" with BC1 on every colour {total['bc1']:.0f} MB")
    with open(f"{work}/choices.json", "w") as handle:
        json.dump(choices, handle, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
