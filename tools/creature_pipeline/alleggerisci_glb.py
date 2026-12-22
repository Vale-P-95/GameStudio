"""Riscrive le texture di un GLB in JPEG 4:4:4 di alta qualità, per il file con lo scheletro che sta accanto a quello statico.

    python alleggerisci_glb.py ingresso.glb uscita.glb [qualità normali 95] [qualità superfici 90]

Il GLB statico resta l'originale senza perdite; quello animato ripete le stesse texture, quindi conviene tenerlo leggero.
Il colore (già JPEG) e le immagini piccole, come gli occhi, passano identiche.
"""
import io
import json
import struct
import sys

import numpy as np
from PIL import Image


def leggi(percorso):
    with open(percorso, "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20 : 20 + n]), b[28 + n :]


def scrivi(percorso, j, dati):
    t = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    t += b" " * (-len(t) % 4)
    dati += b"\0" * (-len(dati) % 4)
    with open(percorso, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(dati)))
        f.write(struct.pack("<II", len(t), 0x4E4F534A) + t)
        f.write(struct.pack("<II", len(dati), 0x004E4942) + dati)


def alleggerisci(entrata, uscita, q_normali=95, q_superfici=90):
    Image.MAX_IMAGE_PIXELS = None
    j, dati = leggi(entrata)
    sorg = lambda t: j["textures"][t["index"]]["source"]
    normali = {sorg(m["normalTexture"]) for m in j["materials"] if "normalTexture" in m}
    superfici = {sorg(m["pbrMetallicRoughness"][k]) for m in j["materials"] for k in ("metallicRoughnessTexture",) if k in m.get("pbrMetallicRoughness", {})}
    nuovi, esito = {}, []
    for i, im in enumerate(j["images"]):
        v = j["bufferViews"][im["bufferView"]]
        q = q_normali if i in normali else q_superfici if i in superfici else 0
        if not q or v["byteLength"] < 1_000_000:
            continue
        o = v.get("byteOffset", 0)
        a = Image.open(io.BytesIO(dati[o : o + v["byteLength"]])).convert("RGB")
        f = io.BytesIO()
        a.save(f, "JPEG", quality=q, subsampling=0, optimize=True)
        if f.tell() >= v["byteLength"]:
            continue
        nuovi[im["bufferView"]] = f.getvalue()
        d = np.abs(np.asarray(a, np.int16) - np.asarray(Image.open(f), np.int16))
        esito.append((im.get("name"), v["byteLength"], f.tell(), round(float(d.mean()), 2)))
        im["mimeType"] = "image/jpeg"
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
    return esito


if __name__ == "__main__":
    for r in alleggerisci(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:5])):
        print("TEXTURE %s %.1f -> %.1f MB, errore medio %.2f/255" % (r[0], r[1] / 1e6, r[2] / 1e6, r[3]))
