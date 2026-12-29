"""Pelle pulita sotto il collo: python3 72_collo.py wren_intero.glb cartella_texture uscita.glb cartella_uscita

La fascia sotto la testa (wren_collo) prendeva i punti della mappa del volto a triangoli stirati: ne uscivano striature
chiare come cicatrici, e all'unione con la testa le due superfici avevano normali diverse di 39 gradi, da cui la riga.
Qui la fascia ha un pezzo di mappa suo, steso, che parte dal colore della testa punto per punto; le normali
dell'unione sono le stesse sui due lati; le pieghe finte in fondo al collo spariscono e resta la grana della pelle.
Lavora sul GLB: posizioni, pesi ed espressioni non cambiano.
"""

import json
import os
import struct
import sys

import cv2
import numpy as np

TIPI = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
QUANTI = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
X0, Y0, ALTO = 60, 40, 440  # posto libero nella mappa del volto, in pixel da 4096
LATO = 4096
SFUMA = 0.025  # metri
BASSO, CIMA = 1.555, 1.590  # quota: sotto la prima la pelle e' tutta rifatta, sopra la seconda resta com'era


def apri(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20 : 20 + n]), bytearray(b[20 + n + 8 :])


def leggi(j, dati, i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(dati[o : o + a["count"] * QUANTI[a["type"]] * TIPI[a["componentType"]]().nbytes]), TIPI[a["componentType"]]).reshape(a["count"], -1).copy()


def aggiungi(j, dati, x, tipo, bersaglio):
    while len(dati) % 4:
        dati.append(0)
    j["bufferViews"].append({"buffer": 0, "byteOffset": len(dati), "byteLength": x.nbytes, "target": bersaglio})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": next(k for k, t in TIPI.items() if t == x.dtype), "count": len(x), "type": tipo}
    if tipo == "VEC3":
        a["min"], a["max"] = x.min(0).tolist(), x.max(0).tolist()
    dati += x.tobytes()
    j["accessors"].append(a)
    return len(j["accessors"]) - 1


def primitiva(j, nome):
    return next(m for m in j["meshes"] if m["name"] in (nome, nome + ".001"))["primitives"][0]


def maglia(j, dati, nome):
    p = primitiva(j, nome)
    d = {k: leggi(j, dati, i) for k, i in p["attributes"].items()}
    d["i"] = leggi(j, dati, p["indices"]).reshape(-1, 3).astype(np.int64)
    return p, d


def unisci(x):
    return np.unique(np.round(x * 1e5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()


def normali_somma(d):
    a, b, c = (d["POSITION"][d["i"][:, k]] for k in range(3))
    f = np.cross(b - a, c - a)
    w = unisci(d["POSITION"])
    n = np.zeros((w.max() + 1, 3))
    for k in range(3):
        np.add.at(n, w[d["i"][:, k]], f)
    return n[w]


def bordo_alto(t):
    """L'anello in fondo alla testa, in ordine, con gli indici dei vertici della testa."""
    w = unisci(t["POSITION"])
    lati = {}
    for f in w[t["i"]]:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            k = (min(a, b), max(a, b))
            lati[k] = lati.get(k, 0) + 1
    vicini = {}
    for (a, b), n in lati.items():
        if n == 1:
            vicini.setdefault(a, []).append(b)
            vicini.setdefault(b, []).append(a)
    primo = {}
    for i, x in enumerate(w):
        primo.setdefault(x, i)
    inizio = min((v for v in vicini if t["POSITION"][primo[v], 1] < 1.53), key=lambda v: t["POSITION"][primo[v], 2])
    giro, prima = [inizio], None
    while True:
        poi = next(x for x in vicini[giro[-1]] if x != prima)
        prima = giro[-1]
        if poi == inizio:
            break
        giro.append(poi)
    return np.array([primo[v] for v in giro])


def leggi_img(p):
    return cv2.imread(p, cv2.IMREAD_UNCHANGED)


def campiona(img, uv):
    s = img.shape[0]
    return cv2.remap(img.astype(np.float32), (uv[:, 0] * s - 0.5).astype(np.float32)[None], (uv[:, 1] * s - 0.5).astype(np.float32)[None], cv2.INTER_LINEAR)[0]


def stendi(giro_y, larga, alta):
    """Ripete a specchio un pezzo di pelle fino a riempire la fascia."""
    while giro_y.shape[1] < larga:
        giro_y = np.concatenate([giro_y, giro_y[:, ::-1]], 1)
    while giro_y.shape[0] < alta:
        giro_y = np.concatenate([giro_y, giro_y[::-1]], 0)
    return giro_y[:alta, :larga]


def salva(j, dati, uscita):
    """Riscrive il GLB senza i dati rimasti orfani."""
    usati = set()
    for m in j["meshes"]:
        for p in m["primitives"]:
            usati |= set(p["attributes"].values()) | {p["indices"]} | {i for t in p.get("targets", []) for i in t.values()}
    usati |= {s["inverseBindMatrices"] for s in j.get("skins", [])}
    assert not j.get("animations") and not any("sparse" in j["accessors"][i] and "bufferView" not in j["accessors"][i] and False for i in usati)
    acc, viste, nuovo, mappa_a, mappa_v = [], [], bytearray(), {}, {}

    def vista(i):
        if i not in mappa_v:
            v = dict(j["bufferViews"][i])
            while len(nuovo) % 4:
                nuovo.append(0)
            o = v.get("byteOffset", 0)
            v["byteOffset"] = len(nuovo)
            nuovo.extend(dati[o : o + v["byteLength"]])
            mappa_v[i] = len(viste)
            viste.append(v)
        return mappa_v[i]

    for i in sorted(usati):
        a = json.loads(json.dumps(j["accessors"][i]))
        if "bufferView" in a:
            a["bufferView"] = vista(a["bufferView"])
        for k in ("indices", "values"):
            if "sparse" in a:
                a["sparse"][k]["bufferView"] = vista(a["sparse"][k]["bufferView"])
        mappa_a[i] = len(acc)
        acc.append(a)
    assert not j.get("images")
    for m in j["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: mappa_a[i] for k, i in p["attributes"].items()}
            p["indices"] = mappa_a[p["indices"]]
            for t in p.get("targets", []):
                for k in t:
                    t[k] = mappa_a[t[k]]
    for s in j.get("skins", []):
        s["inverseBindMatrices"] = mappa_a[s["inverseBindMatrices"]]
    while len(nuovo) % 4:
        nuovo.append(0)
    j["accessors"], j["bufferViews"], j["buffers"] = acc, viste, [{"byteLength": len(nuovo)}]
    testo = json.dumps(j, separators=(",", ":")).encode()
    testo += b" " * (-len(testo) % 4)
    with open(uscita, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(testo) + len(nuovo)) + struct.pack("<I4s", len(testo), b"JSON") + testo)
        f.write(struct.pack("<I4s", len(nuovo), b"BIN\0") + nuovo)


def main():
    glb, texture, uscita, dove = sys.argv[1:5]
    j, dati = apri(glb)
    _, testa = maglia(j, dati, "wren_testa")
    anello = bordo_alto(testa)
    P = testa["POSITION"][anello]
    centro = np.array([(P[:, 0].min() + P[:, 0].max()) / 2, (P[:, 2].min() + P[:, 2].max()) / 2])
    ang = np.arctan2(P[:, 0] - centro[0], P[:, 2] - centro[1])  # 0 davanti, il taglio sta dietro
    o = np.argsort(ang)
    ang, P, anello = ang[o], P[o], anello[o]
    passo = np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1)
    arco = np.r_[0, np.cumsum(passo)]
    lungo = arco[-1]
    ang3 = np.r_[ang - 2 * np.pi, ang, ang + 2 * np.pi]
    arco3 = np.r_[arco[:-1] - lungo, arco[:-1], arco[:-1] + lungo]
    quota3 = np.tile(P[:, 1], 3)
    larga = LATO * 0.845 - 2 * X0
    densa = larga / (lungo * 1.06)
    print("giro del collo %.3f m, %d pixel al metro" % (lungo, densa))
    TP, TU = testa["POSITION"], testa["TEXCOORD_0"]
    f = testa["i"][TP[testa["i"]][:, :, 1].mean(1) < 1.55]
    a3 = 0.5 * np.linalg.norm(np.cross(TP[f[:, 1]] - TP[f[:, 0]], TP[f[:, 2]] - TP[f[:, 0]]), axis=1)
    e1, e2 = TU[f[:, 1]] - TU[f[:, 0]], TU[f[:, 2]] - TU[f[:, 0]]
    print("testa li' vicino: %d pixel al metro" % (LATO * np.sqrt(np.median(0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / a3))))

    for s in ("", "_l1", "_l2"):
        pt, t = maglia(j, dati, "wren_testa" + s)
        pc, c = maglia(j, dati, "wren_collo" + s)
        # le normali dell'unione: somma delle facce dei due lati
        tutto = {"POSITION": np.r_[t["POSITION"], c["POSITION"]], "i": np.r_[t["i"], c["i"] + len(t["POSITION"])]}
        somma = normali_somma(tutto)
        nt = len(t["POSITION"])
        bordo = t["POSITION"][bordo_alto(t)]
        vicini = np.min(np.linalg.norm(tutto["POSITION"][:, None] - bordo[None], axis=2), axis=1) < 0.05
        fonte_p, fonte_n = tutto["POSITION"][vicini], somma[vicini]
        for d, n0 in ((t, 0), (c, nt)):
            dist = np.min(np.linalg.norm(d["POSITION"][:, None] - bordo[None], axis=2), axis=1)
            n = somma[n0 : n0 + len(dist)]
            n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
            # la piega fra collo e petto si distende su due centimetri e mezzo, uguale sui due lati e nei tre livelli
            k = np.where(dist < SFUMA)[0]
            g = np.exp(-0.5 * (np.linalg.norm(d["POSITION"][k][:, None] - fonte_p[None], axis=2) / 0.007) ** 2) @ fonte_n
            g /= np.linalg.norm(g, axis=1)[:, None]
            f = 1 - dist[k, None] / SFUMA
            f = f * f * (3 - 2 * f)
            if d is t:
                n = d["NORMAL"].astype(np.float64)
            n[k] = n[k] * (1 - f) + g * f
            w = (dist < SFUMA)[:, None] if d is t else np.ones((len(dist), 1))
            m = d["NORMAL"] * (1 - w) + n * w
            d["NORMAL"] = (m / np.linalg.norm(m, axis=1)[:, None]).astype(np.float32)
        T = t["TANGENT"][:, :3] - t["NORMAL"] * (t["TANGENT"][:, :3] * t["NORMAL"]).sum(1)[:, None]
        t["TANGENT"][:, :3] = T / np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
        for k in ("NORMAL", "TANGENT"):
            pt["attributes"][k] = aggiungi(j, dati, t[k], "VEC3" if k == "NORMAL" else "VEC4", 34962)
        # la fascia stesa: lungo il giro e verso il basso
        q = c["POSITION"]
        a = np.arctan2(q[:, 0] - centro[0], q[:, 2] - centro[1])
        nuovi, indice, facce = {}, [], []
        for tri in c["i"]:
            b = a[tri].copy()
            if b.max() - b.min() > np.pi:
                b[b < 0] += 2 * np.pi
            r = []
            for v, g in zip(tri, b):
                k = (v, g > np.pi)
                if k not in nuovi:
                    nuovi[k] = len(indice)
                    indice.append((v, g))
                r.append(nuovi[k])
            facce.append(r)
        v = np.array([x[0] for x in indice])
        g = np.array([x[1] for x in indice])
        u = np.interp(g, ang3, arco3)
        giu = np.maximum(np.interp(g, ang3, quota3) - q[v, 1], 0)
        c = {k: x[v] for k, x in c.items() if k != "i"}
        c["TEXCOORD_0"] = np.c_[(X0 + densa * (u + 0.03 * lungo)) / LATO, (Y0 + 24 + densa * giu) / LATO].astype(np.float32)
        lungo_u = np.zeros((len(v), 3))
        F = np.array(facce)
        A, B, D = (c["POSITION"][F[:, k]] for k in range(3))
        ua, ub, ud = (c["TEXCOORD_0"][F[:, k]].astype(float) for k in range(3))
        d1, d2 = ub - ua, ud - ua
        det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
        tan = ((B - A) * d2[:, 1:] - (D - A) * d1[:, 1:]) * np.sign(det)[:, None]
        bit = ((D - A) * d1[:, :1] - (B - A) * d2[:, :1]) * np.sign(det)[:, None]
        bt = np.zeros_like(lungo_u)
        for k in range(3):
            np.add.at(lungo_u, F[:, k], tan)
            np.add.at(bt, F[:, k], bit)
        N = c["NORMAL"]
        T = lungo_u - N * (lungo_u * N).sum(1)[:, None]
        T /= np.maximum(np.linalg.norm(T, axis=1), 1e-12)[:, None]
        # glTF: la bitangente guarda dove la v cala
        verso = np.sign((np.cross(N, T) * -bt).sum(1))
        c["TANGENT"] = np.c_[T, np.where(verso == 0, 1, verso)].astype(np.float32)
        for k, x in c.items():
            pc["attributes"][k] = aggiungi(j, dati, x, {2: "VEC2", 3: "VEC3", 4: "VEC4"}[x.shape[1]], 34962)
        pc["indices"] = aggiungi(j, dati, F.astype(np.uint32).reshape(-1, 1), "SCALAR", 34963)
        stira = np.abs(det) * LATO**2 / np.maximum(np.linalg.norm(np.cross(B - A, D - A), axis=1), 1e-12)
        print("collo" + s, len(v), "vertici, pixel al metro da", *np.sqrt(np.percentile(stira, [1, 50, 99])).round())

    # --- mappe ---
    col, nor, ruv, map_ = (leggi_img(os.path.join(texture, n + ".png")) for n in ("volto_colore", "volto_normale", "volto_rugosita", "wren_mappe"))
    forme = [x.shape for x in (col, nor, ruv, map_)]
    print("mappe", forme)
    y1, y2, x1, x2 = 1640, 2960, 1330, 1700  # fronte: la pelle piu' pulita
    giri = lambda x: np.rot90(x[y1:y2, x1:x2]).astype(np.float32)
    dett = lambda x, k: x - cv2.GaussianBlur(x, (0, 0), k)
    fw, fh = int(larga), ALTO
    # quota di ogni texel del collo della testa
    quota = np.full((LATO, LATO), 9.0, np.float32)
    f = testa["i"][TP[testa["i"]][:, :, 1].mean(1) < CIMA + 0.02]
    for tri in f:
        p = (TU[tri] * LATO * 8).round().astype(np.int32)
        cv2.fillConvexPoly(quota, p, float(TP[tri, 1].mean()), shift=3)
    dentro = (quota < 8).astype(np.float32)
    riga = cv2.GaussianBlur(np.where(quota < 8, quota, 0), (0, 0), 9) / np.maximum(cv2.GaussianBlur(dentro, (0, 0), 9), 1e-4)
    w = np.clip((CIMA - riga) / (CIMA - BASSO), 0, 1) * (cv2.dilate(dentro, np.ones((13, 13))) > 0)
    w = w * w * (3 - 2 * w)

    def grana(x, k):
        return np.tile(dett(stendi(giri(x), 1024, 1024), k), (4, 4) + (1,) * (x.ndim - 2))

    def pulisci(x, largo, forza):
        """Tiene il tono largo, toglie segni e pieghe, rimette la grana della fronte."""
        y = x.astype(np.float32)
        m = dentro[..., None] if x.ndim == 3 else dentro
        tono = cv2.GaussianBlur(y * m, (0, 0), largo) / np.maximum(cv2.GaussianBlur(dentro, (0, 0), largo), 1e-3)[(...,) + (None,) * (x.ndim - 2)]
        return tono + forza * grana(x, 12)

    ww = w[..., None]
    col_n = col.astype(np.float32) * (1 - ww) + pulisci(col, 34, 0.9) * ww
    nor_n = nor.astype(np.float32) * (1 - ww) + pulisci(nor, 60, 0.6) * ww
    # all'unione la normale torna piatta come quella della fascia: niente scalino di luce
    v = np.clip((1.545 - riga) / 0.03, 0, 1)[..., None] * (cv2.dilate(dentro, np.ones((13, 13))) > 0)[..., None]
    nor_n += v * (np.array([255.0, 128.0, 128.0]) - cv2.GaussianBlur(nor_n, (0, 0), 14))
    ruv_n = ruv.astype(np.float32) * (1 - (ww if ruv.ndim == 3 else w)) + pulisci(ruv, 34, 0.8) * (ww if ruv.ndim == 3 else w)

    # --- la fascia: parte dai colori della testa lungo l'unione ---
    giro = (np.arange(fw) + 0.5) / densa - 0.03 * lungo
    dentro_uv = TU[anello].astype(np.float64)
    # un punto poco sopra il bordo, dentro la testa: verso il vertice vicino piu' alto
    su = []
    for i in anello:
        vic = np.argsort(np.linalg.norm(TP - TP[i], axis=1))[:60]
        vic = vic[(TP[vic, 1] > TP[i, 1] + 0.004) & (np.linalg.norm(TU[vic] - TU[i], axis=1) < 0.03)]
        su.append(TU[vic[0]] if len(vic) else TU[i])
    dentro_uv = np.array(su)

    def lungo_il_giro(img, sigma):
        val = campiona(img, dentro_uv).reshape(len(anello), -1)
        fitto = np.linspace(0, lungo, 2000, endpoint=False)
        riga_ = np.stack([np.interp(fitto, np.r_[arco[:-1], lungo], np.r_[val[:, k], val[:1, k]]) for k in range(val.shape[1])], 1)
        n = int(sigma / lungo * 2000)
        nucleo = np.exp(-0.5 * (np.arange(-3 * n, 3 * n + 1) / n) ** 2)
        riga_ = np.stack([np.convolve(np.r_[riga_[-3 * n :, k], riga_[:, k], riga_[: 3 * n, k]], nucleo / nucleo.sum(), "valid") for k in range(riga_.shape[1])], 1)
        return np.stack([np.interp(giro % lungo, fitto, riga_[:, k], period=lungo) for k in range(riga_.shape[1])], 1)

    giu = np.clip((np.arange(fh) - 24) / densa, 0, None)[:, None, None]

    def fascia(img, sigma, forza, medio=None):
        r = lungo_il_giro(img, sigma)
        m = r.mean(0) if medio is None else np.array(medio, float)
        k = np.clip(giu / 0.05, 0, 1)
        base = r[None] * (1 - k) + m * k
        g = stendi(dett(giri(img), 12), fw, fh)
        return base + forza * g.reshape(fh, fw, -1)

    def posa(img, x):
        x = np.clip(x, 0, 255).round().astype(np.uint8)
        img = np.clip(img, 0, 255).round().astype(np.uint8)
        img[Y0 : Y0 + fh, X0 : X0 + fw] = x.reshape(img[Y0 : Y0 + fh, X0 : X0 + fw].shape)
        return img

    col_f = posa(col_n, fascia(np.clip(col_n, 0, 255), 0.006, 0.9))
    piatta = [255.0, 128.0, 128.0] if nor.ndim == 3 and nor.shape[2] == 3 else None
    fn = fascia(np.clip(nor_n, 0, 255), 0.01, 0.6)
    fn = np.array(piatta)[None, None] + 0.6 * stendi(dett(giri(nor), 12), fw, fh)
    nor_f = posa(nor_n, fn)
    ruv_f = posa(ruv_n, fascia(np.clip(ruv_n, 0, 255), 0.006, 0.8))
    k = map_.shape[0] / LATO
    a, b = int(Y0 * k), int(X0 * k)
    h2, w2 = int(fh * k), int(fw * k)
    r = lungo_il_giro(map_, 0.006)
    striscia = cv2.resize(r[None].astype(np.float32), (w2, 1))
    map_n = map_.copy()
    map_n[a : a + h2, b : b + w2] = np.clip(np.repeat(striscia, h2, 0), 0, 255).round().astype(np.uint8).reshape(h2, w2, -1)
    os.makedirs(dove, exist_ok=True)
    for n, x, s in zip(("volto_colore", "volto_normale", "volto_rugosita", "wren_mappe"), (col_f, nor_f, ruv_f, map_n), forme):
        cv2.imwrite(os.path.join(dove, n + ".png"), x.reshape(s))

    salva(j, dati, uscita)


if __name__ == "__main__":
    main()
