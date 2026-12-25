# PROTOTYPE - NOT FOR PRODUCTION
"""Brute-force reference of the coat: photons through a slab of real fibres.

Every fibre is a dielectric cylinder (ior 1.55) hit at a random offset: reflection (R), crossing (TT)
and one inner bounce (TRT), each coloured by the path inside it (Chiang et al. 2016). No Kubelka-Munk
in here: this is what `coat_light.gdshaderinc` has to match.

    python3 fibre_montecarlo.py           writes ../misure/montecarlo.json
"""

import json
import math
import pathlib

import numpy as np

ETA = 1.55
ROUGH = math.radians(9.0)  # longitudinal width of animal hair (Yan 2017: 5 to 13 degrees)
SCALES = math.radians(3.0)  # tilt of the cuticle scales
SPREAD = 0.35  # how far single hairs stray from the lie of the coat
rng = np.random.default_rng(7)


def unit(v):
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def fresnel(cos_i):
    cos_i = np.clip(cos_i, 0.0, 1.0)
    cos_t = np.sqrt(1.0 - (1.0 - cos_i**2) / ETA**2)
    s = (cos_i - ETA * cos_t) / (cos_i + ETA * cos_t)
    p = (ETA * cos_i - cos_t) / (ETA * cos_i + cos_t)
    return 0.5 * (s * s + p * p)


def scatter(w, comb, absorb):
    """One hit of each photon on a hair. Returns new directions, weight kept, forward or back."""
    count = len(w)
    t = unit(comb + SPREAD * rng.normal(size=(count, 3)))
    sin_i = np.sum(w * t, axis=1)
    # A hair seen from its tip is a small target.
    keep = rng.random(count) < np.sqrt(1.0 - np.clip(sin_i, -1, 1) ** 2)
    theta = np.arcsin(np.clip(sin_i, -1, 1))
    h = rng.uniform(-1, 1, count)
    gi = np.arcsin(h)
    f = fresnel(np.cos(theta) * np.cos(gi))
    eta_p = np.sqrt(np.maximum(ETA**2 - np.sin(theta) ** 2, 1e-9)) / np.maximum(np.cos(theta), 1e-3)
    gt = np.arcsin(np.clip(h / eta_p, -1, 1))
    cos_tt = np.sqrt(1.0 - (np.sin(theta) / ETA) ** 2)
    through = np.exp(-absorb * 2.0 * np.cos(gt) / cos_tt)
    a = np.stack([f, (1 - f) ** 2 * through, (1 - f) ** 2 * f * through**2 / (1 - f * through)], 1)
    total = a.sum(1)
    pick = rng.random(count) * total
    p = np.where(pick < a[:, 0], 0, np.where(pick < a[:, 0] + a[:, 1], 1, 2))
    phi = 2 * p * gt - 2 * gi + p * np.pi
    shift = np.array([-2.0, 1.0, 4.0])[p] * SCALES
    wide = np.array([1.0, 0.7, 2.0])[p] * ROUGH
    out = theta + shift + wide * rng.normal(size=count)
    out = np.where(out > np.pi / 2, np.pi - out, np.where(out < -np.pi / 2, -np.pi - out, out))
    # Azimuth measured from where the photon came from: 0 goes back, pi goes on.
    came = unit(-(w - sin_i[:, None] * t) + 1e-9)
    side = np.cross(t, came)
    away = np.cos(phi)[:, None] * came + np.sin(phi)[:, None] * side
    new = np.sin(out)[:, None] * t + np.cos(out)[:, None] * away
    new = np.where(keep[:, None], unit(new), w)
    return new, np.where(keep, total, 1.0), keep


def slab(depth, incoming, absorb, photons=40000, tilt=20.0):
    """Reflected and transmitted share of a beam. `depth` in hairs crossed straight down."""
    comb = np.array([[math.cos(math.radians(tilt)), 0.0, math.sin(math.radians(tilt))]])
    w = np.repeat(np.array([incoming], float), photons, 0)
    z = np.zeros(photons)
    power = np.ones(photons)
    reflected = 0.0
    transmitted = 0.0
    for _ in range(600):
        if len(z) == 0:
            break
        z = z + w[:, 2] * -np.log(rng.random(len(z)))
        up = z > 0.0
        down = z < -depth
        reflected += power[up].sum()
        transmitted += power[down].sum()
        stay = ~(up | down)
        z, w, power = z[stay], w[stay], power[stay]
        if len(z) == 0:
            break
        w, kept, _hit = scatter(w, comb, absorb)
        power = power * kept
        # Russian roulette.
        weak = power < 0.05
        live = ~weak | (rng.random(len(power)) < 0.25)
        power = np.where(weak, power * 4.0, power)[live]
        z, w = z[live], w[live]
    return reflected / photons, transmitted / photons


def one_fibre(absorb, count=400000):
    """Hemispherical forward and backward share of one hair, for a layer lit from above."""
    w = unit(rng.normal(size=(count, 3)))
    w[:, 2] = -np.abs(w[:, 2])
    out, kept, hit = scatter(w, np.array([[1.0, 0.0, 0.0]]), absorb)
    out, kept = out[hit], kept[hit]
    down = out[:, 2] < 0
    return kept[down].sum() / hit.sum(), kept[~down].sum() / hit.sum()


if __name__ == "__main__":
    depths = [1, 2, 3, 5, 8, 12, 18]
    rows = []
    for absorb in [0.01, 0.03, 0.08, 0.2, 0.5, 1.2]:
        forward, back = one_fibre(absorb)
        endless, _ = slab(1e9, (0, 0, -1), absorb)
        half = (math.sin(math.radians(60)), 0.0, -0.5)
        across = (0.0, math.sin(math.radians(60)), -0.5)
        row = {
            "absorb": absorb,
            "forward": forward,
            "back": back,
            "endless": endless,
            "endless_60_along": slab(1e9, half, absorb)[0],
            "endless_60_across": slab(1e9, across, absorb)[0],
            "depths": depths,
            "straight": [slab(d, (0, 0, -1), absorb) for d in depths],
            "slant_60": [slab(d, across, absorb) for d in depths],
        }
        rows.append(row)
        print(json.dumps(row), flush=True)
    where = pathlib.Path(__file__).resolve().parent.parent / "misure"
    where.mkdir(exist_ok=True)
    (where / "montecarlo.json").write_text(json.dumps(rows, indent=1))
