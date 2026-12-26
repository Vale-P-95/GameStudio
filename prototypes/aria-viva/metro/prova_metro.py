#!/usr/bin/env python3
"""PROTOTYPE - NOT FOR PRODUCTION
Tries every judge on made-up pictures, with the defect put in on purpose and without it:
`python3 prova_metro.py`. Leaves with an error when a judge cannot tell them apart."""

import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

import comune
import confronta
import moto
import resa

FAILED = []
SIZE = (180, 320)
Y, X = np.mgrid[0 : SIZE[0], 0 : SIZE[1]].astype(float)


def check(what, good, told=""):
    print("ok " if good else "NO ", what, told)
    if not good:
        FAILED.append(what)


def grain(seed, shape, size):
    return np.random.default_rng(seed).normal(0, size, shape)


def through_8_bits(light):
    """L as it comes back from a PNG."""
    y = np.where(light > 8, ((light + 16) / 116) ** 3, light * 27 / 24389)
    srgb = np.round(comune.to_srgb(y) * 255) / 255
    return comune.lightness(comune.to_linear(srgb))


# --- confronta -----------------------------------------------------------------------------------
def try_compare():
    distance = np.where(X < 160, 20.0, 200.0)
    through = np.exp(-0.005 * distance)
    light = (1 - through)[..., None] * np.array([1.0, 0.8, 0.6]) * (1 + 0.3 * np.sin(X / 9))[..., None]
    truth = np.dstack([light, through])

    def run(change):
        other = truth.copy()
        change(other)
        return confronta.compare(truth, other, distance)[0]

    told = run(lambda a: None)
    check("confronta: uguale = zero", told["passa"] and told["luce"]["massimo"] == 0)

    def brighter(a):
        a[..., :3] *= 1.1

    told = run(brighter)
    check(
        "confronta: luce +10%, solo la luce sbaglia, segno giusto",
        not told["passa"] and told["trasmittanza"]["massimo"] == 0 and told["luce_scarto_con_segno"] > 0.02,
        f"medio {told['luce']['medio']:.3f}",
    )

    def thinner(a):
        a[..., 3] += 0.05

    told = run(thinner)
    good = told["luce"]["massimo"] == 0 and abs(told["trasmittanza"]["medio"] - 0.05) < 1e-9
    check("confronta: trasmittanza +0,05, solo lei sbaglia", good and not told["passa"])

    def bleeding(a):
        a[:] = sum(comune.shifted(a, k, 1) for k in range(-3, 4)) / 7

    told = run(bleeding)
    one = told["trasmittanza"]
    check(
        "confronta: aria sfocata oltre i bordi, errore ai bordi",
        one["medio_ai_bordi"] > 20 * one["medio_altrove"],
        f"{one['medio_ai_bordi']:.4f} contro {one['medio_altrove']:.4f}",
    )

    def noisy(a):
        a[..., :3] *= 1 + grain(1, a.shape[:2], 0.005)[..., None]

    check("confronta: grana dello 0,5% passa", run(noisy)["passa"])

    def broken(a):
        a[5, 5, 0] = np.nan

    told = run(broken)
    check("confronta: un punto rotto non passa", told["punti_rotti"] == 1 and not told["passa"])


# --- resa ----------------------------------------------------------------------------------------
def from_lab(light, croma, hue):
    """sRGB from L, croma and hue in degrees (90 = yellow, 270 = blue)."""
    a, b = croma * np.cos(np.radians(hue)), croma * np.sin(np.radians(hue))
    f = np.stack([(light + 16) / 116 + a / 500, (light + 16) / 116, (light + 16) / 116 - b / 200], axis=-1)
    xyz = np.where(f > 6 / 29, f**3, (f - 4 / 29) * 3 * (6 / 29) ** 2)
    xyz = xyz * comune._TO_XYZ.sum(axis=1)
    return comune.to_srgb(xyz @ np.linalg.inv(comune._TO_XYZ).T)


GOOD_WOOD = {  # middle L, half width of the spread, croma, hue
    "vicino": (12, 9, 14, 50),
    "medio": (22, 9, 13, 60),
    "lontano": (32, 8, 11, 70),
    "fondo": (42, 6.7, 10, 80),
    "aria_sole": (60, 3, 22, 85),
    "aria_ombra": (38, 3, 5, 250),
    "raggio_alto": (75, 2, 25, 85),
    "accanto_alto": (42, 2, 8, 85),
}
GOOD_OPEN = {
    "vicino": (30, 18, 30, 110),
    "medio": (45, 14, 20, 110),
    "fondo": (68, 8, 8, 260),
    "aria_sole": (78, 3, 18, 85),
    "aria_ombra": (55, 3, 6, 260),
}


def painted(view, planes):
    out = np.zeros((360, 640, 3))
    for name, (light, half, croma, hue) in planes.items():
        x0, y0, x1, y1 = resa.VIEWS[view]["riquadri"][name]
        ramp = np.linspace(light - half, light + half, (x1 - x0) * (y1 - y0))
        out[y0:y1, x0:x1] = from_lab(ramp, croma, hue).reshape(y1 - y0, x1 - x0, 3)
    return np.round(out * 255) / 255


def rejected(view, planes, bare):
    spec = resa.VIEWS[view]
    measured = [
        {n: resa.measure(painted(view, p), spec["riquadri"][n]) for n in p} for p in (planes, bare)
    ]
    results = resa.judge(*measured, spec["luogo"], spec["piani"], spec["stesso"])
    return {r[0] for r in results if r[4] == "BOCCIATO"}, results


def try_look():
    check("resa: L e croma tornano", abs(resa.measure(from_lab(np.full((9, 9), 50.0), 20, 90), (0, 0, 640, 360))["L"] - 50) < 0.1)
    known = resa.measure(np.full((4, 4, 3), np.array([0xD3, 0xAB, 0x61]) / 255), (0, 0, 640, 360))
    check("resa: il raggio della tavola #D3AB61 vale L 72 come nello studio", abs(known["L"] - 72) < 1)
    bad, results = rejected("bosco", GOOD_WOOD, GOOD_WOOD)
    loose = [r for r in results if r[4] != "centrato"]
    check("resa: bosco fatto sui bersagli, tutto centrato", not loose, str(loose or ""))
    bad, results = rejected("creste", GOOD_OPEN, GOOD_OPEN)
    check("resa: terra aperta fatta sui bersagli, nessun bocciato", not bad, str(bad or ""))
    # One defect at a time: its target rejects it, the others stay quiet.
    cases = [
        ("velo sul primo piano", {"vicino": (18, 9, 14, 50), "medio": (28, 9, 13, 60), "lontano": (38, 8, 11, 70), "fondo": (50, 7.5, 9, 80)}, {"B1"}),
        ("fondo attaccato al vicino", {"medio": (17, 9, 13, 60), "lontano": (22, 8, 11, 70), "fondo": (27, 7.5, 9, 80)}, {"B2"}),
        ("due piani uguali", {"lontano": (23, 8, 11, 70)}, {"B3"}),
        ("fondo piatto", {"fondo": (42, 1, 9, 80)}, {"B4"}),
        ("fondo grigio", {"fondo": (42, 6.7, 1, 80)}, {"B5"}),
        ("ombra chiara come il sole", {"aria_ombra": (55, 3, 5, 250)}, {"B6"}),
        ("una tinta sola", {"aria_ombra": (38, 3, 21, 85)}, {"B7"}),
        ("raggi deboli", {"raggio_alto": (46, 2, 25, 85)}, {"B8"}),
    ]
    for what, change, expected in cases:
        bad, _ = rejected("bosco", {**GOOD_WOOD, **change}, GOOD_WOOD)
        check(f"resa: {what}", bad == expected, f"{sorted(bad)}")


# --- moto ----------------------------------------------------------------------------------------
def film(count, draw):
    return np.stack([through_8_bits(draw(t)) for t in range(count)])


def post(t, start=40, speed=6, wide=20):
    """A dark post that crosses the picture."""
    left = start + speed * t
    return (X >= left) & (X < left + wide)


def try_motion():
    base = 40 + 15 * np.sin(X / 60) + Y / 12
    still = film(12, lambda t: base)
    drift = film(12, lambda t: 40 + 15 * np.sin((X - 2 * t) / 60) + Y / 12)
    shaking = film(12, lambda t: base + grain(t, SIZE, 2.0))
    pulse = film(12, lambda t: base + (1.5 if t % 2 else -1.5))
    for what, one, wanted in (
        ("ferma", still, False),
        ("che scorre liscia", drift, False),
        ("con grana che cambia", shaking, True),
        ("che pulsa", pulse, True),
    ):
        told = moto.judge(one)[0]
        found = "sfarfallio_p95" in told["fuori_limite"]
        check(f"moto: sfarfallio, aria {what}: {'si' if wanted else 'no'}", found == wanted, f"{told['sfarfallio_p95']:.3f}")

    # The post hides bright air; with a memory of 90% the uncovered air stays dark for a while.
    def crossing(keep):
        air = [np.where(post(t), 6.0, 24.0) for t in range(20)]
        kept = [air[0]]
        for one in air[1:]:
            kept.append(kept[-1] * keep + one * (1 - keep))
        return film(20, lambda t: np.where(post(t), 12.0, 30.0 + Y / 20) + kept[t])

    clean, dirty = crossing(0.0), crossing(0.9)
    bare = film(20, lambda t: np.where(post(t), 12.0, 30.0 + Y / 20))
    for what, extra in (("da sola", {}), ("con --nudi", {"bare": bare}), ("con --fermi", {"settled": clean})):
        good, bad = (moto.judge(one, **extra)[0] for one in (clean, dirty))
        told = f"{good.get('scia_p95', float('nan')):.2f} contro {bad.get('scia_p95', float('nan')):.2f}"
        ok = "scia_p95" in good and "scia_p95" not in good["fuori_limite"] and "scia_p95" in bad["fuori_limite"]
        check(f"moto: scia dietro un palo, misura {what}", ok, told)
    check("moto: senza niente che passa la scia non si inventa", "scia_p95" not in moto.judge(still)[0])

    ramp = 30 + X / 10
    curve = 30 + 20 * np.exp(-((X - 150) ** 2 + (Y - 80) ** 2) / 4000)
    edge = np.where(X + Y / 3 > 170, 62.0, 30.0) + X / 20
    shade = np.where(X + Y / 3 > 170, 33.0, 30.0) + X / 20
    blocks = curve[Y.astype(int) // 12 * 12 + 6, np.minimum(X.astype(int) // 12 * 12 + 6, SIZE[1] - 1)]
    for what, one, extra, wanted in (
        ("sfumatura liscia", ramp, {}, False),
        ("macchia morbida", curve, {}, False),
        ("sfumatura con grana fine", ramp + grain(3, SIZE, 0.4), {}, False),
        ("bordo vero di un oggetto", edge, {}, False),
        ("sfumatura a gradini di 2 L", np.round(ramp / 2) * 2, {}, True),
        ("macchia a quadretti", blocks, {}, True),
        ("ombra vera, col riferimento", shade, {"truth": shade}, False),
        ("gradini, col riferimento liscio", np.round(ramp / 2) * 2, {"truth": ramp}, True),
    ):
        extra = {k: film(1, lambda t, v=v: v) for k, v in extra.items()}
        told = moto.judge(film(1, lambda t, one=one: one), **extra)[0]
        found = "gradini_percento" in told["fuori_limite"]
        check(f"moto: gradini, {what}: {'si' if wanted else 'no'}", found == wanted, f"{told['gradini_percento']:.2f}%")


# --- files ---------------------------------------------------------------------------------------
def try_files():
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        data = np.arange(2 * 3 * 4, dtype="<f4")
        (folder / "x_aria.bin").write_bytes(data.tobytes())
        (folder / "x.json").write_text('{"larghezza": 3, "altezza": 2}')
        raw = comune.read_raw(folder / "x_aria.bin", 4)
        check("file: righe dall'alto, 4 numeri a punto", raw.shape == (2, 3, 4) and raw[1, 0, 0] == 12)
        Image.new("RGB", (4, 4), (119, 119, 119)).save(folder / "g.png")
        check("file: grigio 119 = L 50", abs(comune.picture_lightness(folder / "g.png")[0, 0] - 50) < 0.1)


if __name__ == "__main__":
    try_files()
    try_compare()
    try_look()
    try_motion()
    print("ESITO:", f"{len(FAILED)} prove fallite" if FAILED else "tutto torna")
    raise SystemExit(1 if FAILED else 0)
