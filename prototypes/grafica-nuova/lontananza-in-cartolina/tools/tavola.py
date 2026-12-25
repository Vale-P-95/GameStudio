# PROTOTYPE - NOT FOR PRODUCTION
"""Misura le immagini della prova e compone confronto.jpg.

Uso: python3 -I tavola.py <cartella_immagini> <confronto.jpg>
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

cartella, uscita = sys.argv[1], sys.argv[2]


def leggi(nome):
    return np.asarray(Image.open(f"{cartella}/{nome}.png").convert("RGB"), dtype=np.float64)


def diff(a, b, maschera=None):
    d = np.abs(a - b).mean(axis=2)
    return d[maschera] if maschera is not None else d.ravel()


def nitidezza(a, maschera):
    y = a @ np.array([0.2126, 0.7152, 0.0722])
    g = np.abs(np.diff(y, axis=1))[:-1, :] + np.abs(np.diff(y, axis=0))[:, :-1]
    return g[maschera[:-1, :-1]].mean()


def riga(d):
    return f"media {d.mean():.3f}  p99 {np.percentile(d, 99):.1f}  pixel>8: {100 * (d > 8).mean():.2f}%"


lontano = (diff(leggi("settori_a"), leggi("cart_a")) > 4).reshape(540, 960)
print(f"maschera lontano: {100 * lontano.mean():.1f}% dello schermo ({lontano.sum()} pixel)")
for p in ["a", "b", "c"]:
    n, c, r = leggi("nativo_" + p), leggi("cart_" + p), leggi("rif_" + p)
    print(f"posa {p}: cart-nativo tutto   {riga(diff(c, n))}")
    m = lontano if p == "a" else np.ones(lontano.shape, bool)
    if p == "a":
        print(f"         cart-nativo lontano {riga(diff(c, n, m))}")
    print(f"         nativo-rif {diff(n, r, m).mean():.3f}   cart-rif {diff(c, r, m).mean():.3f}")
    print(f"         nitidezza nativo {nitidezza(n, m):.3f}  cart {nitidezza(c, m):.3f}  rif {nitidezza(r, m):.3f}")
for nome in ["ss10_a", "cart_a", "ss20_a", "cart_r90_a", "cart_r250_a"]:
    c = leggi(nome)
    print(f"{nome}: vs nativo {diff(c, leggi('nativo_a')).mean():.3f}  vs rif {diff(c, leggi('rif_a'), lontano).mean():.3f}"
          f"  nitidezza lontano {nitidezza(c, lontano):.3f}")
for m in [2, 8, 25]:
    d = diff(leggi(f"vecchia_{m}"), leggi(f"nativo_m{m}"))
    print(f"cache vecchia di {m} m: {riga(d)}")

misure = json.load(open(f"{cartella}/misure.json"))
for moto in ["passo", "volo"]:
    n = len(misure[moto + "_cart"])
    cart = [leggi(f"{moto}_cart_{i:02d}") for i in range(n)]
    nat = [leggi(f"{moto}_nativo_{i:02d}") for i in range(n)]
    d = [diff(c, x).mean() for c, x in zip(cart, nat)]
    p = [100 * (diff(c, x) > 24).mean() for c, x in zip(cart, nat)]
    tc = [diff(cart[i], cart[i - 1]).mean() for i in range(1, n)]
    tn = [diff(nat[i], nat[i - 1]).mean() for i in range(1, n)]
    print(f"{moto}: {n} fotogrammi, cart-nativo media {np.mean(d):.3f} max {max(d):.3f}; pixel>24 medio {np.mean(p):.3f}% max {max(p):.3f}%")
    print(f"       cambio fra fotogrammi: cart {np.mean(tc):.3f}  nativo {np.mean(tn):.3f}; ridisegni {misure[moto + '_ridisegni']}")
    for chiave in ["draw", "prim", "draw_ombre", "prim_ombre", "sec"]:
        a = np.mean([x[chiave] + x.get("cache_" + chiave, 0) for x in misure[moto + "_cart"]])
        b = np.mean([x[chiave] for x in misure[moto + "_nativo"]])
        print(f"       {chiave}: cart (con cache) {a:.3f}  nativo {b:.3f}")
for k in ["vram_nativo", "vram_cartolina", "byte_cache", "byte_cache_ss10", "byte_cache_ss20",
          "dim_settore", "sec_nativo", "sec_cartolina_ferma", "sec_cartolina_aggiorna",
          "ridisegni_in_rotazione", "separati", "multimesh"]:
    print(k, misure[k])

# Tavola: intero, ritagli ingranditi, moto, disocclusione.
font = ImageFont.load_default(size=18)


def pezzo(nome, box=None, scala=1.0, titolo=""):
    im = Image.open(f"{cartella}/{nome}.png").convert("RGB")
    if box:
        im = im.crop(box)
    im = im.resize((int(im.width * scala), int(im.height * scala)), Image.NEAREST if scala > 1 else Image.LANCZOS)
    ImageDraw.Draw(im).text((8, 6), titolo, font=font, fill="white", stroke_width=3, stroke_fill="black")
    return im


def mappa(a, b, titolo):
    d = np.clip(diff(leggi(a), leggi(b)).reshape(540, 960) * 8, 0, 255).astype(np.uint8)
    im = Image.fromarray(d).convert("RGB")
    ImageDraw.Draw(im).text((8, 6), titolo, font=font, fill="yellow")
    return im


ultimo = len(misure["volo_cart"]) - 1
taglio = (240, 170, 480, 290)
righe = [
    [pezzo("nativo_a", titolo="NATIVO"), pezzo("cart_a", titolo="CARTOLINA R=150 m")],
    [mappa("cart_a", "nativo_a", "differenza x8"), pezzo("settori_a", titolo="in colore: cio' che viene dalla cache")],
    [pezzo("nativo_a", taglio, 4, "nativo x4 (cucitura)"), pezzo("cart_a", taglio, 4, "cartolina x4")],
    [pezzo("nativo_a", (560, 120, 800, 240), 4, "nativo x4 (monti)"), pezzo("cart_a", (560, 120, 800, 240), 4, "cartolina x4")],
    [pezzo(f"volo_nativo_{ultimo:02d}", titolo=f"volo 30 m/s, fot. {ultimo}: nativo"),
     pezzo(f"volo_cart_{ultimo:02d}", titolo="cartolina ammortizzata")],
    [pezzo("nativo_m25", titolo="+25 m: nativo"), pezzo("vecchia_25", titolo="caso limite: cache ferma da 25 m")],
    [pezzo("nativo_m25", (200, 130, 520, 290), 3, "nativo x3"), pezzo("vecchia_25", (200, 130, 520, 290), 3, "cache vecchia x3")],
]
alt = sum(r[0].height for r in righe) + 4 * len(righe)
tavola = Image.new("RGB", (1924, alt), (20, 20, 20))
y = 0
for r in righe:
    tavola.paste(r[0], (0, y))
    tavola.paste(r[1], (964, y))
    y += r[0].height + 4
tavola.save(uscita, quality=90)
