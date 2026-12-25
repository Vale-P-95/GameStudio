#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""test_choose.py [<work>]   1. real one-texel pits score like noise, so the score cannot excuse an error;
2. an AO map over the limit is refused whatever its score; 3. every choice in <work> is within its limits."""
import json
import sys

import numpy as np

import bench
import choose

rng = np.random.default_rng(1)
n = 1024
seen = np.ones((n, n), bool)
pits = np.full((n, n, 1), 220, np.uint8)
at = rng.integers(0, n, (60000, 2))
pits[at[:, 0], at[:, 1]] = 60
grain = np.clip(200 + rng.normal(0, 20, (n, n, 1)), 0, 255).astype(np.uint8)
scores = [bench.noise_share(a, seen, 0) for a in (pits, grain)]
print(f"score of real pits {scores[0]:.2f}, of noise {scores[1]:.2f}: not told apart")
assert min(scores) > 0.9

good = {"ao": 0.0, "ao_p99": 0.0, "rough": 0.0, "rough_p99": 0.0, "metal": 0.0, "metal_p99": 0.0}
packed = {"role": "packed", "noise": [0.99, 0, 0]}
assert choose.fits("bc7/2", packed, good, False)
assert not choose.fits("bc7/2", packed, good | {"ao": 0.073}, False)
assert not choose.fits("bc7/2", packed, good | {"ao_p99": 0.225}, False)

if len(sys.argv) > 1:
    work = sys.argv[1]
    maps = json.load(open(f"{work}/inventory.json"))["maps"]
    errors, choices = json.load(open(f"{work}/errors.json")), json.load(open(f"{work}/choices.json"))
    worst = 0.0
    for m in maps:
        if m["role"] == "packed":
            e = errors[m["key"]][choices[m["key"]] + "/godot"]
            worst = max(worst, e["ao"], e["rough"], e["metal"])
    print(f"worst rms of the chosen AO/roughness/metal maps {worst:.3f}, limit {choose.DATA_RMS}")
    assert worst <= choose.DATA_RMS
print("ok")
