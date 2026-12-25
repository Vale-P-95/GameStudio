# PROTOTYPE - NOT FOR PRODUCTION
"""Prints one line per walk in /tmp/flusso-livelli: the numbers of the table in README.md."""
import glob, json, os
from statistics import mean

for path in sorted(glob.glob("/tmp/flusso-livelli/*/result.json")):
    data = json.load(open(path))
    result, rows = data["result"], data["rows"]
    name = os.path.basename(os.path.dirname(path))
    mode = result["options"]["mode"]
    line = f"{name:15s}"
    if mode != "compare":
        line += (f" textures MB mean {result['textures_mean_mb']:.0f} peak {result['textures_peak_mb']:.0f}"
                 f" info peak {result['info_peak_mb']:.0f} total peak {result['total_peak_mb']:.0f}")
    if mode == "full":
        print(line)
        continue
    walk = [r for r in rows if r["phase"] == "walk"]
    jump = [r for r in rows if r["phase"] == "teleport"]
    first = lambda level: next((i for i, r in enumerate(jump) if all(x["worst"] <= level for x in jump[i:])), -1)
    line += (f" | debt walk {sum(r['debt'] > 0 for r in walk)}/{len(walk)} worst {max(r['worst'] for r in walk)}"
             f" | jump: whole after {first(0)} frames, within 1 level after {first(1)}"
             f" | step us {result['step_median_us']}/{result['step_p99_us']}/{result['step_max_us']}"
             f" | swap us {result['swap_median_us']}/{result['swap_max_us']} in {result['swap_frames']} frames"
             f" | upload {result['stats']['uploaded_bytes'] / 2**20:.0f} MB, worst frame {result['most_uploaded_mb']:.0f}"
             f" | alive peak {result['alive_peak_mb']:.0f} bias {max(0, result['stats']['bias'])}")
    print(line)
    for phase, part in (("walk", walk), ("jump", jump)):
        for late in (False, True):
            seen = [r for r in part if "max_difference" in r and (r["debt"] > 0) == late]
            if seen:
                print(f"    {phase} {'late' if late else 'on time'}: {len(seen)} pictures,"
                      f" {sum(r['max_difference'] > 0 for r in seen)} different, max {max(r['max_difference'] for r in seen)},"
                      f" mean of worst {max(r['mean_difference'] for r in seen):.3f}, mean {mean(r['mean_difference'] for r in seen):.3f}")
