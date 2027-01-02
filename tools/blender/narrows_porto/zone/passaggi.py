"""I passaggi fra un suolo e l'altro su tutta la mappa: niente piu' tagli netti fra erba, ghiaia, ardesia, roccia e muri.

    godot --headless --path . res://tools/godot/harbour_surfaces.tscn -- CARTELLA     (che cosa si disegna)
    python3 passaggi.py CARTELLA [conta]                                               (numpy scipy embreex; niente Blender)

Una griglia di raggi dall'alto trova i piani morbidi (prato, sentiero, piazzale d'ardesia) e, cella per cella, che cosa c'e' accanto:

- un altro suolo morbido di colore diverso: una fascia larga ALONE con il colore di mezzo, che sparisce a macchie dai due lati;
- un muro o una rupe: la stessa terra sale di qualche centimetro ai loro piedi, irregolare;
- roccia o lastre alla stessa quota o poco sotto: la terra ci passa sopra per mezzo metro e si dirada.

La fascia e' stesa sul mondo con lo stesso materiale del prato (orlo_terreno), quindi dove lo copre coincide con lui: nessuna
texture nuova. I pezzi, a riquadri di LATO metri, entrano in raccordi.glb accanto a quelli di raccordi.py: si rilancia dopo di lui.
Con `conta` non scrive: dice quanti metri di confine restano netti.
"""
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from scipy.spatial import cKDTree

RADICE = Path(__file__).resolve().parents[4]
AMBIENTI = RADICE / "assets/art/environments"
USCITA = AMBIENTI / "narrows_porto/raccordi.glb"
PASSO = 0.25  # (m)
ZONA = ((-52.0, 94.0), (-70.5, 4.0))
LATO = 16.0  # (m)
STRATI = 7
LABBRO = -0.05  # m: la roccia in piano piu' bassa di cosi' fa vedere il taglio del foglio
ALONE = 7  # celle da un lato e dall'altro di un cambio di suolo
GRADINO = 0.35  # oltre, il vicino e' un muro oppure un orlo (m)
SOPRA = 0.014  # quanto la fascia sta sopra il suolo (m)
MORBIDI = ("prato", "cava")
# quanto sale la terra contro cio' che tocca (m); quello che non c'e' non la ferma e non la riceve
SALE = (
    (r"rupe|cava|roccia|affiora|scisto|masso", 0.24),
    (r"pietra|arenaria|granito|calce|blocchi|giunta|intonaco|mattone", 0.16),
    (r"lastra|ardesia|larice|legno|trave|assi", 0.05),
)
# dove una strada battuta attraversa il bordo di due fogli l'erba non la taglia: x da, a; z del lato della rupe ai due capi; z dell'altro lato
VARCHI = ((45.6, 54.0, -54.9, -56.3, -52.3),)
NOME = "lembo_passaggio_"
NOSTRI = (NOME, "lembo_cuore_", "lembo_mensola_", "fondazione_")  # cio' che aggiungono questi script: si misura senza


def onda(p, passo, seme):
    g = p / passo
    c = np.floor(g).astype(np.int64)
    r = g - c
    r = r * r * (3 - 2 * r)
    somma = np.zeros(len(p))
    for a in np.ndindex(2, 2):
        k = (c + a) @ np.array([73856093, 83492791]) + seme * 7919
        k = (k ^ (k >> 13)) * 1274126177 & 0x7FFFFFFF
        somma += ((k ^ (k >> 16)) & 0xFFFF) / 65535 * np.prod(np.where(np.array(a) == 1, r, 1 - r), 1)
    return somma


def apri(file):
    b = file.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20 : 20 + n]), b[28 + n :]


def dati(j, blocco, k):
    a = j["accessors"][k]
    s = j["bufferViews"][a["bufferView"]]
    tipo = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
    largo = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    return np.frombuffer(blocco, tipo, a["count"] * largo, s.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, largo)


class Suoli:
    """Colonne di piani: per ogni punto della griglia le quote che si incontrano scendendo, e di che cosa sono."""

    def __init__(self, cartella, via=()):
        elenco = json.loads((cartella / "surfaces.json").read_text())
        q = np.memmap(cartella / "surfaces.bin", "<f4").reshape(-1, 3, 3)
        forme, chi, da = [], [], 0
        self.nomi, self.morbido, self.sale = [], [], []
        for e in elenco:
            n = e["corners"] // 3
            m = e["material"]
            m = "" if any(x in e["name"] for x in (*NOSTRI, *via)) or "orlo_terreno" in m else m
            sale = next((s for r, s in SALE if re.match(r, m)), 0.0)
            # un piano morbido e' un foglio di terra: le pareti della cava hanno lo stesso materiale ma sono roccia
            morbido = m.removesuffix(".tres") in MORBIDI and not re.search(r"fronte|piede|lembo", e["name"] + e["path"])
            if morbido or sale:
                forme.append(np.array(q[da : da + n]))
                chi.append(np.full(n, len(self.nomi), np.int32))
                self.nomi.append((e["path"], m))
                self.morbido.append(MORBIDI.index(m.removesuffix(".tres")) + 1 if morbido else 0)
                self.sale.append(sale)
            da += n
        self.q, self.chi = np.concatenate(forme), np.concatenate(chi)
        self.morbido, self.sale = np.array(self.morbido), np.array(self.sale)
        self.scena = rtcore_scene.EmbreeScene()
        TriangleMesh(self.scena, self.q)
        self.xs, self.zs = (np.arange(a, b, PASSO) for a, b in ZONA)
        self._scendi()

    def _scendi(self):
        x, z = np.meshgrid(self.xs, self.zs, indexing="ij")
        n = x.size
        y = np.full(n, 40.0)
        self.quote, self.pezzi, self.ripidi = (np.zeros((STRATI, *x.shape)) for _ in range(3))
        giu = np.tile(np.float32([0, -1, 0]), (n, 1))
        for k in range(STRATI):
            vivi, trovato = y.copy(), np.full(n, -1)
            da = np.arange(n)
            for _ in range(6):  # i fogli di spalle non si vedono
                r = self.scena.run(np.float32(np.c_[x.ravel()[da], vivi[da], z.ravel()[da]]), giu[da], query="INTERSECT", output=True)
                p = r["primID"]
                ok = p >= 0
                da, p, t = da[ok], p[ok], r["tfar"][ok]
                if not len(da):
                    break
                vivi[da] -= t
                davanti = self._normali(p)[:, 1] > 0
                trovato[da[davanti]] = p[davanti]
                da = da[~davanti]
                vivi[da] -= 1e-3
            ok = trovato >= 0
            self.quote[k] = np.where(ok, vivi, -99.0).reshape(x.shape)
            self.pezzi[k] = np.where(ok, self.chi[np.maximum(trovato, 0)], -1).reshape(x.shape)
            alto = np.zeros(n)
            alto[ok] = self._normali(trovato[ok])[:, 1]
            self.ripidi[k] = (alto < 0.5).reshape(x.shape)
            y = np.where(ok, vivi - 0.12, -50.0)
        self.pezzi = self.pezzi.astype(int)

    def _normali(self, p):
        t = self.q[p].astype(float)
        n = -np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def tinte():
    """Colore dei vertici di ogni prato, per nome del foglio: battuto e verde."""
    fogli = {}
    for file in (*sorted((AMBIENTI / "narrows_porto").glob("*_terra.glb")), USCITA, AMBIENTI / "narrows_riva/riva_porto.glb"):
        j, blocco = apri(file)
        for nodo in j["nodes"]:
            s = j["meshes"][nodo["mesh"]]["primitives"][0]
            if j["materials"][s["material"]]["name"] == "prato" and "COLOR_0" in s["attributes"]:
                colore = dati(j, blocco, s["attributes"]["COLOR_0"])
                colore = colore[:, :2] / (np.iinfo(colore.dtype).max if colore.dtype.kind == "u" else 1)
                fogli[f"{file.stem}/{nodo['name']}"] = cKDTree(dati(j, blocco, s["attributes"]["POSITION"])), colore
    return fogli


def nodi(s):
    """I nodi della griglia: piani morbidi, e i loro vicini duri gia' con la quota a cui arriva la terra."""
    forma = s.pezzi.shape[1:]
    k, i, j = np.nonzero((s.pezzi >= 0) & (s.morbido[np.maximum(s.pezzi, 0)] > 0) & (s.ripidi == 0))
    libero = np.ones(len(k), bool)  # non sotto un pavimento appena sopra
    for a in range(STRATI):
        q = s.quote[a, i, j]
        libero &= ~((a < k) & (q - s.quote[k, i, j] < 0.5))
    return k[libero], i[libero], j[libero], forma


def costruisci(cartella, conta=False):
    s = Suoli(cartella)
    k, i, j, (ni, nj) = nodi(s)
    quota = s.quote[k, i, j]
    tipo = s.morbido[s.pezzi[k, i, j]]
    colori = tinte()
    punti = np.c_[s.xs[i], quota, s.zs[j]]
    tinta = np.zeros((len(k), 2))
    for foglio in np.unique(s.pezzi[k, i, j]):
        suoi = s.pezzi[k, i, j] == foglio
        nome = "/".join(s.nomi[foglio][0].split("/")[-2:])
        if nome in colori:
            albero, colore = colori[nome]
            tinta[suoi] = colore[albero.query(punti[suoi], k=3)[1]].mean(1)
    tinta[tipo == 2] = (1.0, 0.1)
    erba = (tipo == 1).astype(float)
    colonna = {}
    for n, (a, b) in enumerate(zip(i, j)):
        colonna.setdefault((a, b), []).append(n)

    def morbido_vicino(n, di, dj):
        for m in colonna.get((i[n] + di, j[n] + dj), ()):
            if abs(quota[m] - quota[n]) < GRADINO:
                return m
        return -1

    croce = ((1, 0), (-1, 0), (0, 1), (0, -1))
    vicini = np.array([[morbido_vicino(n, *d) for d in croce] for n in range(len(k))])
    # 1. cambi di suolo fra piani morbidi
    c = np.c_[tinta[:, 0], erba]
    c_vic = np.where(vicini[..., None] >= 0, c[vicini], c[:, None])
    fogli = s.pezzi[k, i, j]
    altro = (vicini >= 0) & (fogli[vicini] != fogli[:, None])  # dentro un foglio i sentieri sfumano gia'
    cambio = ((np.abs(c_vic - c[:, None]).max(2) > 0.2) & altro).any(1)
    passi = np.full(len(k), 99)
    passi[cambio] = 0
    for g in range(ALONE):
        accanto = np.where(vicini >= 0, passi[vicini], 99).min(1)
        passi = np.minimum(passi, accanto + 1)
    dolce = np.c_[tinta, erba]
    for _ in range(26):
        dolce = (dolce + np.where(vicini[..., None] >= 0, dolce[vicini], dolce[:, None]).sum(1)) / 5
    # il confine va avanti e indietro, non resta una riga diritta
    piega = (onda(punti[:, [0, 2]], 1.1, 41) + 0.6 * onda(punti[:, [0, 2]], 0.45, 43) - 0.8) * 1.5
    dolce[:, 0] = np.clip(dolce[:, 0] + piega * 4 * dolce[:, 0] * (1 - dolce[:, 0]) * 0.45, 0, 1)
    copre = np.clip(1.15 - passi / ALONE * 1.15, 0, 1)
    for x0, x1, zr0, zr1, zv in VARCHI:
        x, y, z = punti.T
        qui = (x > x0) & (x < x1) & (z > -56.0) & (z < zv) & (np.abs(y - 23.0) < 0.3)
        # lingue d'erba lunghe e corte dalla parte della rupe, un filo al piede del muro
        lembo = zr0 + (zr1 - zr0) * (x - x0) / (x1 - x0) + 1.5 * (onda(punti[:, [0, 2]], 1.5, 51) - 0.45) + 0.7 * (onda(punti[:, [0, 2]], 0.5, 52) - 0.5)
        muro = zv - 0.35 - 0.5 * onda(punti[:, [0, 2]], 0.9, 53)
        battuto = np.clip(0.5 + (z - lembo) * 1.3, 0.08, 1) * np.clip(1.1 - (z - muro) * 1.2, 0.35, 1)
        dolce[qui] = np.c_[battuto, 0.25 + 0.5 * onda(punti[:, [0, 2]], 1.3, 54), np.ones(len(x))][qui]
        passi[qui] = np.minimum(passi[qui], ALONE)
        capi = np.clip(np.minimum(x - x0, x1 - x) / 1.2, 0, 1)
        copre = np.where(qui, np.maximum(copre, capi), copre)
    vicino = (passi <= ALONE)[:, None]
    dolce = np.where(vicino, dolce, np.c_[tinta, erba])
    # 2. vicini duri
    duri = {}
    netti = {"suolo su suolo": cambio.sum() * PASSO / 2, "muri e rocce": 0.0, "roccia e lastre in piano": 0.0}
    orlo = np.zeros(len(k), bool)
    otto = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    for n in range(len(k)):
        for di, dj in otto:
            a, b = i[n] + di, j[n] + dj
            if not (0 <= a < ni and 0 <= b < nj) or morbido_vicino(n, di, dj) >= 0:
                continue
            h = s.quote[:, a, b]
            ok = (h > quota[n] - GRADINO) & (s.pezzi[:, a, b] >= 0) & (s.morbido[np.maximum(s.pezzi[:, a, b], 0)] == 0)
            if not ok.any():
                continue
            t = np.nonzero(ok)[0][-1]  # il piu' basso fra quelli che stanno qui o sopra
            su = h[t] - quota[n]
            # un pezzo sospeso sopra la testa non tocca terra
            sotto = h[t + 1] if t + 1 < STRATI else -99
            if su > 1.2 and sotto > -90 and s.pezzi[t, a, b] != s.pezzi[min(t + 1, STRATI - 1), a, b] and sotto < quota[n] - GRADINO and su > 2.5:
                continue
            sale = s.sale[s.pezzi[t, a, b]]
            orlo[n] = True
            if di == 0 or dj == 0:
                netti["muri e rocce" if su > 0.06 else "roccia e lastre in piano"] += PASSO
            duri.setdefault((a, b), []).append((n, su, h[t], sale))
    if conta:
        return netti
    V, C = [], []
    usati = np.nonzero(orlo | (passi < ALONE + 1))[0]
    # la prima fila di celle libere accanto all'orlo serve a far sparire la fascia
    allargati = np.unique(np.r_[usati, vicini[np.nonzero(orlo)[0]].ravel()])
    allargati = allargati[allargati >= 0]
    alta = quota.copy()  # dove due fogli si accavallano la fascia passa sopra il labbro del piu' alto
    for _ in range(2):
        accanto = np.where(vicini >= 0, alta[vicini], -99)
        alta = np.maximum(alta, np.where((accanto - quota[:, None] < 0.2) & (passi <= 1)[:, None], accanto, -99).max(1))
    for n in allargati:
        V.append((s.xs[i[n]], alta[n] + SOPRA, s.zs[j[n]]))
        C.append((*dolce[n, :2], max(copre[n], 0.9 if orlo[n] else 0.0), dolce[n, 2]))
    posto = {n: m for m, n in enumerate(allargati)}
    coppie, duro, larghi = {}, {}, []
    for n in allargati:
        coppie.setdefault((i[n], j[n]), []).append((quota[n], posto[n]))

    def nodo_libero(elenco, a, b, h):
        return any(abs(q - h) < GRADINO for q, _ in elenco.get((a, b), ()))

    for (a, b), voci in duri.items():
        voci.sort(key=lambda v: v[1])
        fatti = []
        for n, su, h, sale in voci:
            if any(abs(quota[n] - f) < GRADINO for f in fatti):
                continue
            fatti.append(quota[n])
            r = onda(np.array([[s.xs[a], s.zs[b]]]), 0.7, 31)[0]
            y = quota[n] + min(su, sale * (0.35 + 0.9 * r)) + SOPRA
            duro.setdefault((a, b), []).append((quota[n], len(V)))
            V.append((s.xs[a], y, s.zs[b]))
            piano = su <= 0.06
            C.append((*dolce[n, :2], (0.9 if su < LABBRO else 0.62 if piano else 0.5) + 0.3 * (r - 0.5), dolce[n, 2]))
            if piano:
                larghi.append((a, b, n, h, [0.5, 0.12] if su < LABBRO else [0.12]))
    # sulla pietra in piano la terra va avanti ancora un poco e si dirada; sotto un labbro va avanti un passo in piu'
    for a, b, n, h, copre_qui in larghi:
        for di, dj in otto:
            x, z = a + di, b + dj
            if not (0 <= x < ni and 0 <= z < nj) or nodo_libero(coppie, x, z, h) or nodo_libero(duro, x, z, h):
                continue
            q = s.quote[:, x, z]
            q = q[np.abs(q - h) < 0.16]
            if len(q):
                duro.setdefault((x, z), []).append((quota[n], len(V)))
                V.append((s.xs[x], q[0] + SOPRA, s.zs[z]))
                C.append((*dolce[n, :2], copre_qui[0], dolce[n, 2]))
                if copre_qui[1:]:
                    larghi.append((x, z, n, q[0], copre_qui[1:]))
    F = []

    def nodo(a, b, h):
        for elenco in (coppie, duro):
            for q, m in elenco.get((a, b), ()):
                if abs(q - h) < GRADINO:
                    return m
        return -1

    for a, b in sorted({(a + da, b + db) for a, b in (*coppie, *duro) for da in (-1, 0) for db in (-1, 0)}):
        viste = set()
        for da, db in ((0, 0), (1, 0), (0, 1), (1, 1)):
            for h, _ in (*coppie.get((a + da, b + db), ()), *duro.get((a + da, b + db), ())):
                q = [nodo(a + x, b + y, h) for x, y in ((0, 0), (0, 1), (1, 1), (1, 0))]
                if tuple(q) in viste:
                    continue
                viste.add(tuple(q))
                if min(q) >= 0:
                    F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
                elif sum(m >= 0 for m in q) == 3:
                    F.append(tuple(m for m in q if m >= 0))
    V, C, F = np.array(V), np.clip(np.array(C), 0, 1), np.array(F)
    F = F[C[F][..., 2].max(1) > 0.05]  # niente triangoli del tutto trasparenti
    return V, C, F, netti


def normali(V, F):
    n = np.zeros_like(V)
    t = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for a in range(3):
        np.add.at(n, F[:, a], t)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def a_riquadri(V, C, F):
    """I passaggi, girati verso l'alto e divisi a riquadri: fuori vista non si disegnano."""
    t = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    F = np.where((t[:, 1] < 0)[:, None], F[:, ::-1], F)
    n = normali(V, F)
    dove = np.floor(V[F].mean(1)[:, [0, 2]] / LATO).astype(int)
    for r in np.unique(dove, axis=0):
        usati, f = np.unique(F[(dove == r).all(1)], return_inverse=True)
        yield f"{NOME}{r[0]}_{r[1]}".replace("-", "m"), "orlo_terreno", V[usati], n[usati], C[usati], f.reshape(-1, 3)


def metti(nuovi, prefisso):
    """Toglie da raccordi.glb i pezzi con questo prefisso e ci mette quelli nuovi."""
    import raccordi

    j, blocco = apri(USCITA)
    pezzi = []
    for nodo in j["nodes"]:
        if not nodo["name"].startswith(prefisso):
            p = j["meshes"][nodo["mesh"]]["primitives"][0]
            v, n, c = (dati(j, blocco, p["attributes"][a]) for a in ("POSITION", "NORMAL", "COLOR_0"))
            uv = [dati(j, blocco, p["attributes"]["TEXCOORD_0"])] if "TEXCOORD_0" in p["attributes"] else []
            pezzi.append((nodo["name"], j["materials"][p["material"]]["name"], v, n, c / 255, dati(j, blocco, p["indices"]).reshape(-1, 3), *uv))
    nuovi = list(nuovi)
    raccordi.scrivi(pezzi + nuovi, USCITA)
    print(prefisso, "triangoli", sum(len(p[5]) for p in nuovi), "pezzi", len(nuovi), "file", USCITA.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    if sys.argv[2:] == ["conta"]:
        print(costruisci(Path(sys.argv[1]), True))
    else:
        V, C, F, netti = costruisci(Path(sys.argv[1]))
        print({a: round(float(b)) for a, b in netti.items()})
        metti(a_riquadri(V, C, F), NOME)
