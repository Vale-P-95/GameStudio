"""Prepara le texture di un GLB alla compressione e alle mipmap di Godot. Da eseguire per ultimo, sul GLB già esportato.

    python texture_per_godot.py ingresso.glb uscita.glb [qualità normali 95] [qualità superfici 90]

1. Normali: le basi image-to-3D hanno punti in cui la normale punta dentro la superficie. Blender li tollera, Godot
   ricostruisce la terza componente dalle prime due e mostra macchie nere. Qui tornano rivolte in fuori.
2. Bordi: il colore rimasto fra le isole UV si mescola nelle mipmap e da lontano dà briciole chiare o scure sulle cuciture.
   Qui ogni texel vuoto prende il valore dell'isola più vicina.
3. Peso: normali e superfici in JPEG 4:4:4. Il colore resta PNG se lo era, altrimenti torna JPEG di qualità 97.

Le immagini senza normali (occhi, bocca) passano identiche.
"""
import io
import sys

import cv2
import numpy as np
from PIL import Image

from alleggerisci_glb import leggi, scrivi

TIPI = {5126: "<f4", 5125: "<u4", 5123: "<u2"}
LIMITE = 0.3  # sotto questo valore di z (72 gradi) la normale viene raddrizzata


def valori(j, dati, i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    k = {"SCALAR": 1, "VEC2": 2}[a["type"]]
    return np.frombuffer(dati, TIPI[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)


def coperti(j, dati, materiale, lato):
    """Texel toccati da almeno un triangolo del materiale."""
    g = np.zeros((lato, lato), np.uint8)
    for mesh in j["meshes"]:
        for p in mesh["primitives"]:
            if p.get("material") != materiale:
                continue
            uv = valori(j, dati, p["attributes"]["TEXCOORD_0"])[valori(j, dati, p["indices"])[:, 0]].reshape(-1, 3, 2)
            for t in (uv * lato * 16 - 8).round().astype(np.int32):
                cv2.fillConvexPoly(g, t, 1, shift=4)
    return g > 0


def raddrizza(n, dentro):
    """Normali rivolte in fuori: più puntano dentro, meno inclinazione conservano. Restituisce la quota corretta."""
    v = n[dentro].astype(np.float32) / 127.5 - 1
    male = v[:, 2] < LIMITE
    x = v[male]
    t = np.clip((x[:, 2] + 0.1) / (LIMITE + 0.1), 0, 1)
    x[:, :2] *= (0.95 * t * t * (3 - 2 * t))[:, None]
    x[:, 2] = np.sqrt(np.clip(1 - (x[:, :2] ** 2).sum(1), 0.36, 1))
    v[male] = x / np.linalg.norm(x, axis=1, keepdims=True)
    n[dentro] = ((v + 1) * 127.5).round().clip(0, 255).astype(np.uint8)
    return float(male.mean())


def riempi(a, dentro):
    """Ogni texel vuoto prende il valore del texel pieno più vicino."""
    _, etichette = cv2.distanceTransformWithLabels((~dentro).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    pieni = np.zeros(etichette.max() + 1, np.int64)
    pieni[etichette[dentro]] = np.flatnonzero(dentro)
    return a.reshape(-1, 3)[pieni[etichette]]


def prepara(entrata, uscita, q_normali=95, q_superfici=90):
    Image.MAX_IMAGE_PIXELS = None
    j, dati = leggi(entrata)
    nuovi = {}
    for i, m in enumerate(j["materials"]):
        if "normalTexture" not in m:
            continue
        pbr = m["pbrMetallicRoughness"]
        ruoli = {"normali": m["normalTexture"], "colore": pbr.get("baseColorTexture"), "superfici": pbr.get("metallicRoughnessTexture")}
        for ruolo, t in ruoli.items():
            if t is None:
                continue
            im = j["images"][j["textures"][t["index"]]["source"]]
            v = j["bufferViews"][im["bufferView"]]
            o = v.get("byteOffset", 0)
            a = np.array(Image.open(io.BytesIO(dati[o : o + v["byteLength"]])).convert("RGB"))
            dentro = coperti(j, dati, i, a.shape[0])
            corrette = raddrizza(a, dentro) if ruolo == "normali" else 0.0
            f = io.BytesIO()
            png = ruolo == "colore" and im["mimeType"] == "image/png"
            q = {"normali": q_normali, "colore": 97, "superfici": q_superfici}[ruolo]
            Image.fromarray(riempi(a, dentro)).save(f, *(["PNG"] if png else ["JPEG"]), **({} if png else dict(quality=q, subsampling=0, optimize=True)))
            im["mimeType"] = "image/png" if png else "image/jpeg"
            nuovi[im["bufferView"]] = f.getvalue()
            print("TEXTURE %s %s %.1f -> %.1f MB, isole %.0f%%, normali corrette %.1f%%" % (m["name"], ruolo, v["byteLength"] / 1e6, f.tell() / 1e6, 100 * dentro.mean(), 100 * corrette))
    pezzi, p = [], 0
    for i, v in enumerate(j["bufferViews"]):
        o = v.get("byteOffset", 0)
        x = nuovi.get(i, dati[o : o + v["byteLength"]])
        v["byteOffset"], v["byteLength"] = p, len(x)
        x += b"\0" * (-len(x) % 4)
        pezzi.append(x)
        p += len(x)
    j["buffers"][0]["byteLength"] = p
    scrivi(uscita, j, b"".join(pezzi))


if __name__ == "__main__":
    prepara(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:5]))
