#!/usr/bin/env python3
"""PROTOTYPE - NOT FOR PRODUCTION
Numbers of the race, from out/confronto: `python3 misura.py foto|msaa|vetri|moto`."""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "metro"))
import comune
import confronta
import moto
import resa

OUT = HERE.parents[1] / "out" / "confronto"
SIZE = (360, 640)
BRIGHT = 64.0
METHODS = ("celle", "celle400", "copia", "formula")
VIEWS = ("bosco", "casa", "valle", "muro")


def raw(name, channels=4, size=SIZE):
    return np.fromfile(OUT / f"{name}.bin", np.float32).reshape(*size, channels).astype(float)


def seen(light):
    return comune.lightness(light[..., :3] @ comune.LUMA)


def air_of(view, air, method):
    """Light and transmittance from the pictures with every surface black and bright."""
    path = OUT / f"{view}_{air}_{method}_aria.bin"
    if (OUT / f"{view}_{air}_{method}_bianco.bin").exists() and method != "rif":
        black, white = (raw(f"{view}_{air}_{method}_{c}") for c in ("nero", "bianco"))
        through = (white - black)[..., :3].mean(axis=-1) / BRIGHT
        np.dstack([black[..., :3], through]).astype(np.float32).tofile(path)
        path.with_name(path.name.replace("_aria.bin", ".json")).write_text(
            json.dumps({"larghezza": SIZE[1], "altezza": SIZE[0]})
        )
    return raw(path.stem) if path.exists() else None


def blur(picture, radius):
    for axis in (0, 1):
        picture = sum(comune.shifted(picture, k, axis) for k in range(-radius, radius + 1)) / (2 * radius + 1)
    return picture


def shafts(truth, method, good):
    """Share of the fine relief of the light (under ~30 px) that is kept, and how alike it is."""
    a, b = (seen(x) - blur(seen(x), 15) for x in (truth, method))
    a, b = a[good], b[good]
    return b.std() / a.std(), np.corrcoef(a, b)[0, 1]


def stills():
    print("vista aria     metodo    luce med/95%   T med/95%      L med/95%/max     segno  entro160: luce T   rilievo somigl. | fuori: neri raggio(rif)")
    for air in ("piena", "semplice"):
        for view in VIEWS:
            if not (OUT / f"{view}_{air}_rif_aria.bin").exists():
                continue
            truth = raw(f"{view}_{air}_rif_aria")
            scene = raw(f"{view}_{air}_rif_scena")[..., :3]
            far = raw(f"{view}_{air}_rif_distanza", 1)[..., 0]
            for method in METHODS:
                got = air_of(view, air, method)
                if got is None:
                    continue
                told, maps = confronta.compare(truth, got, far, scene)
                near = far < 160
                n = [maps[k][near].mean() for k in ("luce", "trasmittanza")]
                keep, alike = shafts(truth, got, near & ~confronta.near_edges(far, 3))
                pic = comune.read_picture(OUT / f"{view}_{air}_{method}.png")
                ref = comune.read_picture(OUT / f"{view}_{air}_rif.png")
                more = ""
                bare_path = OUT / f"{view}_piena_nuda.png"
                if bare_path.exists():
                    bare = comune.picture_lightness(bare_path)
                    dark = bare <= np.percentile(bare[240:], 5)
                    dark[:240] = False
                    up = [(comune.lightness(comune.to_linear(p) @ comune.LUMA) - bare)[dark].mean() for p in (pic, ref)]
                    more = f" +{up[0]:.1f}(+{up[1]:.1f})"
                boxes = resa.VIEWS.get(view, {}).get("riquadri", {})
                for part in ("alto", "piede"):
                    if f"raggio_{part}" in boxes:
                        r = [resa.measure(p, boxes[f"raggio_{part}"])["luce"] / resa.measure(p, boxes[f"accanto_{part}"])["luce"] for p in (pic, ref)]
                        more += f" {part} {r[0]:.2f}({r[1]:.2f})"
                l, t, c = told["luce"], told["trasmittanza"], told["chiarezza"]
                print(
                    f"{view:6}{air:9}{method:9} {l['medio']:.3f}/{l['p95']:.3f}  {t['medio']:.4f}/{t['p95']:.4f}  "
                    f"{c['medio']:.2f}/{c['p95']:.2f}/{c['massimo']:.1f}  {told['luce_scarto_con_segno']:+.3f}  "
                    f"{n[0]:.3f} {n[1]:.4f}  {keep:.2f} {alike:.2f} | bordi L {c.get('medio_ai_bordi', 0):.2f} altrove {c.get('medio_altrove', 0):.2f}{more}"
                )


def box2(a):
    return a.reshape(360, 2, 640, 2, -1).mean(axis=(1, 3))


def msaa(view="bosco"):
    big = (720, 1280)
    air, scene = raw(f"{view}_piena_rif2x_aria", 4, big), raw(f"{view}_piena_rif2x_scena", 4, big)
    far = raw(f"{view}_piena_rif2x_distanza", 1, big)[..., 0]
    # As the screen does: each sample is brought to the range of the screen, then the mean.
    truth = box2(scene[..., :3] * air[..., 3:] + air[..., :3])
    bare = box2(scene[..., :3])
    edges = box2(confronta.near_edges(far, 1).astype(float)[..., None])[..., 0] > 0
    lo, hi = (far.reshape(360, 2, 640, 2).__getattribute__(k)(axis=(1, 3)) for k in ("min", "max"))
    leaf = (hi > 1e8) & (lo < 160)
    print(f"{view}: punti ai bordi {100 * edges.mean():.0f}%")
    floor = None
    for name in ("nuda", "celle", "formula"):
        for tail in ("_msaa", ""):
            path = f"{view}_piena_{name}{tail}_finale"
            if not (OUT / f"{path}.bin").exists():
                continue
            off = seen(raw(path)) - seen(bare if name == "nuda" else truth)
            e = off[edges]
            tint = np.linalg.norm(comune.lab(raw(path)[..., :3]) - comune.lab(bare if name == "nuda" else truth), axis=-1)
            print(
                f"{name + tail:14} ai bordi medio {np.abs(e).mean():.2f} 95% {np.percentile(np.abs(e), 95):.2f} "
                f"99% {np.percentile(np.abs(e), 99):.1f} segno {e.mean():+.2f}  altrove {np.abs(off[~edges]).mean():.2f}  "
                f"colore, foglia contro cielo {tint[leaf].mean():.1f}"
            )


def glass(view='valle'):
    scene = raw(f"{view}_vetri_rif_scena")[..., :3]
    back, front = raw(f"{view}_vetri_rif_aria"), raw(f"{view}_vetri_rif_solidi_aria")
    d0, d1 = (raw(f"{view}_vetri_rif{s}_distanza", 1)[..., 0] for s in ("", "_solidi"))
    own = raw(f"{view}_vetri_rif_solidi_scena")[..., :3]
    here = d1 < d0 * 0.999 - 0.01
    x, y = np.meshgrid(np.arange(640), np.arange(360))
    behind = scene * back[..., 3:] + back[..., :3]
    flame = here & (own[..., 0] > own[..., 2] * 4)
    water = here & (own[..., 2] < 0.2) & ~flame
    pane = here & ~flame & ~water
    truth = behind.copy()
    fogged = own * front[..., 3:] + front[..., :3]
    truth[pane] = (behind * 0.65 + fogged * 0.35)[pane]
    truth[water] = (behind * 0.4 + fogged * 0.6)[water]
    truth[flame] = (behind + own * front[..., 3:])[flame]
    np.save(OUT / "vetri_vero.npy", truth)
    print("T davanti/dietro:", {n: (round(front[..., 3][m].mean(), 2), round(back[..., 3][m].mean(), 2)) for n, m in (("vetro", pane), ("acqua", water), ("fiamma", flame))})
    for name in ("celle", "formula"):
        got = raw(f"{view}_vetri_{name}_finale")[..., :3]
        for what, m in (("vetro", pane), ("acqua", water), ("fiamma", flame), ("resto", ~comune.grow(here, 2))):
            off = (seen(got) - seen(truth))[m]
            colour = [np.round(a[m].mean(axis=0), 3).tolist() for a in (got, truth)]
            print(f"{name:8} {what:7} L medio {off.mean():+.2f} |{np.abs(off).mean():.2f}| 95% {np.percentile(np.abs(off), 95):.2f} luce {colour[0]} vera {colour[1]}")
        add = (got - behind)[flame].mean(axis=0) / (own * front[..., 3:])[flame].mean(axis=0)
        print(f"{name:8} luce della fiamma rimasta, rgb: {np.round(add, 2)}")


def film():
    for view in ("bosco", "casa"):
        for name in ("rif", "celle", "copia", "formula"):
            folder = OUT / "moto" / f"{view}_{name}"
            if not folder.exists():
                continue
            get = lambda kind, who: moto.frames(OUT / kind / f"{view}_{who}") if (OUT / kind / f"{view}_{who}").exists() else None
            pictures, bare, truth = get("moto", name), get("moto", "nuda"), get("moto", "rif")
            told, maps = moto.judge(pictures, bare, get("fermi", name), None if name == "rif" else truth)
            comune.sheet(list(maps.items()), OUT / f"moto_{view}_{name}.png")
            off = np.abs(pictures - truth)
            shake = np.abs(np.diff(pictures - truth, axis=0))
            print(view, name, {k: round(v, 3) if isinstance(v, float) else v for k, v in told.items()})
            print(f"     contro il riferimento: medio {off.mean():.2f} 95% {np.percentile(off, 95):.2f}; tremolio dell'errore 95% {np.percentile(shake, 95):.2f}")


if __name__ == "__main__":
    {"foto": stills, "msaa": lambda: [msaa(v) for v in ("bosco", "muro")], "vetri": glass, "moto": film}[sys.argv[1]]()
