"""La roccia che manca dietro ai fogli del terreno: senza, fra un prato, un muro e una parete si vede il mare.

    godot --headless --path . res://tools/godot/harbour_surfaces.tscn -- CARTELLA     (che cosa si disegna, senza il sottofondo)
    python3 sottofondo.py CARTELLA                                                    (trimesh embreex manifold3d scipy; niente Blender)

Ogni pezzo finito (prato, pavimento, parete, muro) e' un foglio fatto per conto suo, che finisce dove finisce la sua forma grigia; sotto e
dietro non c'e' niente. Dove due fogli non si toccano, o uno si ritira dall'orlo, la vista passa. Le forme grigie invece sono piene e sanno
dove c'e' terra: qui se ne prende la pelle, appena piu' dentro, e si tiene solo dove nessun foglio la copre e da un punto raggiungibile
la si vedrebbe. Ai margini la pelle scende dietro il foglio vicino e lo incrocia, cosi' la giunta si chiude. Sta sempre dentro la forma
grigia che ferma Wren: non sporge e non cambia nessun percorso.

Scrive sottofondo.glb. Si rilancia dopo ogni modifica a prati, rupi, muri o piani.

NON FINITO (1/1/2027): restano fori e schegge ai margini e troppa superficie; il modello non e' ancora nella scena.
"""
import json
import re
import struct
import sys
from pathlib import Path

import manifold3d as m3
import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from trimesh.ray.ray_pyembree import RayMeshIntersector

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[3]
DATI = json.loads((RADICE / "src/levels/narrows_porto/data/zone_grigio.json").read_text())
USCITA = RADICE / "assets/art/environments/narrows_porto/sottofondo.glb"
# le forme grigie che sono terra piena (il resto e' arredo, case, barche)
TERRA = re.compile(
    r"^(rupe|riempimento|Piano della|Pianerottolo|Uscita|Testa della [rds]|Strada della cava|Pineta|Salita alla|fronte|ciglio|[cC]engia|pendio|muretto del piazz"
    r"|fondo della cava|piazz|Piazzale|scivolo|Terrazza|Banchina|contraff|Discesa|Ripiano|sperone|Rampa|Rimessa delle barche pav|Locanda pav|Veleria pav|raccordo|arco"
    r"|spalla|Spalla|parete della cant|roccia della cant|pilastro della cant|gradino della bocca|Alta, |Case, )"
)
SCARTO = 0.05  # quanto la pelle sta dentro la forma grigia (m)
MAGLIA = 0.38  # lato dei triangoli (m)
RIENTRO = 3.6  # una rupe scolpita rientra fino a qui: e' disegno, non un buco (m)
VICINO = 0.5  # accanto a prati, muri e pavimenti il salto non puo' essere piu' di cosi' (m)
GIU = 5.0  # di quanto la roccia continua sotto le forme grigie (m)
FONDALE = -7.0  # piu' in basso non si arriva a guardare (m)
RIVA = -1.4  # dove non si arriva a guado basta fino a qui: sotto c'e' l'acqua (m)
ALLA_MANO = 9.0  # un muro o un prato piu' lontano di cosi' da dove si guarda non chiede giunte fini (m)
OLTRE = 4.0  # un vuoto lascia vedere qualcosa di piu' lontano di cosi' (m)
DIETRO = 0.15  # di quanto il margine passa dietro il foglio vicino (m)
SGUARDI = 40  # da quanti punti si prova a vedere ogni faccia
TRATTO = 16.0  # lato dei pezzi in cui si divide il modello (m)
LEVANTE = ((46, 92, 1.5), (-12, 8, 1.5))  # il fondale ai piedi della cava, dove Wren arriva a guado (x, z, passo)
ROCCE = ("rupe_fondo", "rupe.", "affiora", "scisto", "masso")
NON_COPRE = ("ciottolo", "corda")


def onda(p, passo, seme):
    """Rumore morbido fra 0 e 1, sempre uguale nello stesso punto."""
    g = p / passo
    c = np.floor(g).astype(np.int64)
    r = g - c
    r = r * r * (3 - 2 * r)
    somma = np.zeros(len(p))
    for angolo in np.ndindex(2, 2, 2):
        k = (c + angolo) @ np.array([73856093, 19349663, 83492791]) + seme * 7919
        k = (k ^ (k >> 13)) * 1274126177 & 0x7FFFFFFF
        somma += ((k ^ (k >> 16)) & 0xFFFF) / 65535 * np.prod(np.where(np.array(angolo) == 1, r, 1 - r), 1)
    return somma


def solido(p):
    if "scatola" in p:
        b = np.array(p["scatola"], float)
        return m3.Manifold.cube(tuple(b[3:] - b[:3])).translate(tuple(b[:3]))
    v, f = np.array(p["vertici"], np.float32).reshape(-1, 3), np.array(p["facce"], np.uint32).reshape(-1, 3)
    for lato in (f, f[:, ::-1]):
        maglia = m3.Mesh(v, lato)
        maglia.merge()
        m = m3.Manifold(maglia)
        if m.status() == m3.Error.NoError and m.volume() > 0:
            return m
    return m3.Manifold.hull_points(v.astype(float))


def terra():
    pezzi = [p for p in DATI["pezzi"] if p.get("materiale") in ("roccia", "piano") and TERRA.match(p["nome"])]
    solidi = [solido(p) for p in pezzi]
    # le forme grigie si fermano poco sotto il mare: la roccia scende fino al fondale
    solidi += [s.translate((0, -GIU, 0)) for s in solidi if s.bounding_box()[1] < 0]
    return m3.Manifold.batch_boolean(solidi, m3.OpType.Add)


class Disegno:
    """Le superfici che si vedono in gioco, con il loro davanti."""

    def __init__(self, cartella):
        q = np.fromfile(cartella / "surfaces.bin", "<f4").reshape(-1, 3, 3)
        self.elenco = json.loads((cartella / "surfaces.json").read_text())
        chi = np.repeat(np.arange(len(self.elenco)), [e["corners"] // 3 for e in self.elenco])
        via = [i for i, e in enumerate(self.elenco) if e["material"].startswith(NON_COPRE) or "sottofondo" in e["name"]]
        tieni = ~np.isin(chi, via)
        self.q, self.chi = q[tieni], chi[tieni]
        self.maglia = trimesh.Trimesh(self.q.reshape(-1, 3), np.arange(len(self.q) * 3).reshape(-1, 3), process=False)
        self.davanti = -self.maglia.face_normals  # Godot gira le facce al contrario di trimesh
        self.raggi = RayMeshIntersector(self.maglia)
        roccia = np.array([e["material"].startswith(ROCCE) for e in self.elenco])
        self.e_roccia = roccia[self.chi]
        # un punto ogni 20 cm di cio' che non e' roccia: prati, muri, pavimenti
        c = self.q[~self.e_roccia].mean(1)
        uno = np.unique(np.floor(c / 0.2).astype(np.int64) @ np.array([1, 4096, 4096 * 4096]), return_index=True)[1]
        self.posati, self.posati_di = c[uno], self.chi[~self.e_roccia][uno]

    def primo(self, o, d, giri=8):
        """Distanza e faccia del primo foglio visto dal davanti; quelli di spalle non si disegnano e non fermano."""
        t, f = np.full(len(o), np.inf), np.full(len(o), -1)
        vivi, da = np.arange(len(o)), np.zeros(len(o))
        for _ in range(giri):
            if not len(vivi):
                break
            tri, raggio = self.raggi.intersects_id(o[vivi] + d[vivi] * da[vivi][:, None], d[vivi], multiple_hits=False)
            k, n = vivi[raggio], self.davanti[tri]
            verso = (n * d[k]).sum(1)
            s = ((self.q[tri, 0] - o[k]) * n).sum(1) / np.where(np.abs(verso) < 1e-9, 1e-9, verso)
            ok = verso < 0
            t[k[ok]], f[k[ok]] = s[ok], tri[ok]
            vivi = k[~ok]
            da[vivi] = np.maximum(s[~ok], da[vivi]) + 1e-3
        return t, f


    def fuori(self, o):
        """Falso dove la telecamera e' finita dentro una roccia che sporge: da li' si vede il rovescio dei fogli, non un vuoto."""
        di_spalle = np.zeros(len(o), int)
        for d in np.random.default_rng(5).normal(size=(16, 3)):
            d = np.tile(d / np.linalg.norm(d), (len(o), 1))
            tri, i = self.raggi.intersects_id(o, d, multiple_hits=False)
            di_spalle[i] += (self.davanti[tri] * d[i]).sum(1) > 0
        return di_spalle < 2


# ------------------------------------------------------------------ da dove si guarda
def _punti(o, tutti):
    if isinstance(o, dict):
        for v in o.values():
            _punti(v, tutti)
    elif isinstance(o, list):
        terne = [x for x in o if isinstance(x, list) and len(x) == 3 and all(isinstance(y, (int, float)) for y in x)]
        if len(o) == 3 and all(isinstance(x, (int, float)) for x in o):
            tutti.append(o)
        elif len(terne) == len(o) and len(o) > 1:
            a = np.array(terne, float)
            for p, q in zip(a[:-1], a[1:]):
                tutti.extend(p + (q - p) * t for t in np.linspace(0, 1, max(2, int(np.linalg.norm(q - p) / 0.8))))
        else:
            for v in o:
                _punti(v, tutti)


def occhi():
    """Gli occhi di Wren e la telecamera attorno a lei, in ogni punto a cui si arriva a piedi dai percorsi della pianta."""
    V, F, n = [], [], 0
    for p in DATI["pezzi"]:
        if "scatola" in p:
            b = np.array(p["scatola"], float)
            m = trimesh.creation.box(bounds=[b[:3], b[3:]])
            v, f = m.vertices, m.faces
        else:
            v, f = np.array(p["vertici"], float).reshape(-1, 3), np.array(p["facce"]).reshape(-1, 3)
        V.append(v)
        F.append(f + n)
        n += len(v)
    corpi = trimesh.Trimesh(np.concatenate(V), np.concatenate(F), process=False)
    raggi = RayMeshIntersector(corpi)

    def libero(a, b):
        v = b - a
        q, i, _ = raggi.intersects_location(a, v / np.linalg.norm(v, axis=1)[:, None], multiple_hits=False)
        k = np.full(len(a), np.inf)
        k[i] = np.linalg.norm(q - a[i], axis=1)
        return k

    via = []
    for chiave in ("percorsi", "luoghi", "strada_alta", "giro_del_relitto"):
        _punti(DATI[chiave], via)
    via = np.array(via, float)
    x, z = (a.ravel() for a in np.meshgrid(np.arange(-52, 95, 0.9), np.arange(-90, 40, 0.9)))
    y, piedi = np.full(len(x), 60.0), []
    for _ in range(10):
        q, i, t = raggi.intersects_location(np.c_[x, y, z], np.tile((0, -1.0, 0), (len(x), 1)), multiple_hits=False)
        piedi.append(q[corpi.face_normals[t][:, 1] > 0.6])
        y = np.full(len(x), -99.0)
        y[i] = q[:, 1] - 0.05
    p = np.concatenate(piedi)
    p = p[np.isfinite(cKDTree(via).query(p, distance_upper_bound=7)[0])] + (0, 0.1, 0)
    p = p[libero(p, p + (0, 1, 0)) > 1.6]
    tutti = np.r_[p, via]
    coppie = cKDTree(tutti * (1, 1.6, 1)).query_pairs(1.45, output_type="ndarray")
    a, b = tutti[coppie[:, 0]] + (0, 0.9, 0), tutti[coppie[:, 1]] + (0, 0.90001, 0.00001)
    lungo = np.linalg.norm(b - a, axis=1)
    coppie = coppie[(libero(a, b) > lungo) & (libero(b, a) > lungo)]
    gruppo = connected_components(coo_matrix((np.ones(len(coppie)), coppie.T), (len(tutti),) * 2), directed=False)[1]
    vale = np.bincount(gruppo[len(p):], minlength=gruppo.max() + 1) >= 4
    testa = p[vale[gruppo[:len(p)]]] + (0, 1.45, 0)
    viste = [testa]
    for giro in np.arange(0, 2 * np.pi, np.pi / 3):
        for su in (0.7, -0.5):
            v = np.array([np.cos(giro) * 2.8, su, np.sin(giro) * 2.8])
            k = np.clip(libero(testa, testa + v) - 0.3, 0, np.linalg.norm(v))
            viste.append(testa + v / np.linalg.norm(v) * k[:, None])
    return np.concatenate(viste)


def a_guado(disegno):
    """Chi cammina sul fondale guarda da sotto il pelo dell'acqua, e l'acqua da sotto non si disegna."""
    x, z = (a.ravel() for a in np.meshgrid(*(np.arange(*lato) for lato in LEVANTE)))
    o = np.c_[x, np.full(len(x), 40.0), z]
    t, f = disegno.primo(o, np.tile((0, -1.0, 0), (len(o), 1)))
    fondo = np.array([e["name"].endswith("/Bed") for e in disegno.elenco])[disegno.chi[f]] & (f >= 0)
    piedi = (o - np.c_[t * 0, t, t * 0])[fondo]
    return np.concatenate([piedi + (0, su, 0) for su in (0.4, 1.0, 1.6)])


# ------------------------------------------------------------------ la pelle
def scoperte(pelle, disegno, guardo):
    """Quali facce della pelle non hanno un foglio davanti o poco dietro, e quali di queste si vedrebbero."""
    c, n = pelle.triangles_center, pelle.face_normals
    rientra = disegno.primo(c + n * 0.35, -n)[0] - 0.35
    alto = n[:, 1] > 0.7
    vicini = cKDTree(guardo)
    posati = disegno.posati[np.isfinite(vicini.query(disegno.posati, distance_upper_bound=ALLA_MANO, workers=-1)[0])]
    accanto = np.isfinite(cKDTree(posati * (1, 2, 1)).query(c * (1, 2, 1), distance_upper_bound=1.1, workers=-1)[0])
    limite = np.where(alto & accanto, VICINO, RIENTRO)
    nuda = rientra > limite
    # in cima a una rupe la spalla e' tonda: il foglio c'e', ma piu' in basso. Va bene, se sopra non poggia niente
    spalla = np.where(nuda & ~accanto & (np.abs(n[:, 1]) < 0.7))[0]
    giu = -n[spalla] + (0, -1, 0)
    nuda[spalla] = disegno.primo(c[spalla] + n[spalla] * 0.1, giu / np.linalg.norm(giu, axis=1)[:, None])[0] > RIENTRO * 1.4
    fondo = np.where((c[:, 0] > LEVANTE[0][0]) & (c[:, 2] > LEVANTE[1][0] - 4), FONDALE, RIVA)
    nuda &= (n[:, 1] > -0.7) & (c[:, 1] > fondo)
    vista = np.zeros(len(c), bool)
    caso = np.random.default_rng(3)
    chi = np.where(nuda)[0]
    for _ in range(SGUARDI):
        # meta' degli sguardi da vicino, meta' da dovunque entro 70 m
        raggio = caso.choice((4.0, 9.0, 20.0, 70.0))
        meta = c[chi] + n[chi] * raggio * 0.6 + caso.normal(size=(len(chi), 3)) * raggio * (0.5, 0.15, 0.5)
        lontano, quale = vicini.query(meta, distance_upper_bound=raggio, workers=-1)
        o = guardo[np.minimum(quale, len(guardo) - 1)]
        d = c[chi] + n[chi] * 0.01 - o
        lungo = np.linalg.norm(d, axis=1)
        d /= lungo[:, None]
        ok = np.where(((d * n[chi]).sum(1) < -0.03) & np.isfinite(lontano))[0]
        # oggi, oltre quella faccia, si vede altra roccia vicina? Allora e' una piega della rupe, non un vuoto
        libero = disegno.primo(o[ok], d[ok])[0] > lungo[ok] + OLTRE
        vista[chi[ok[libero]]] = True
        chi = chi[~vista[chi]]
    return nuda, vista


def allarga(pelle, scelte, giri):
    for _ in range(giri):
        tocca = np.zeros(len(pelle.vertices), bool)
        tocca[pelle.faces[scelte]] = True
        scelte = scelte | tocca[pelle.faces].any(1)
    return scelte


def scrivi(pezzi, uscita):
    """glTF con sole posizioni, normali e colori: i materiali della riva si stendono da soli nel mondo."""
    j = {"asset": {"version": "2.0", "generator": "sottofondo.py"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": []}
    dati = b""
    materiali = []
    for nome, materiale, v, n, c, f in pezzi:
        if materiale not in materiali:
            materiali.append(materiale)
            j["materials"].append({"name": materiale})
        chiavi = []
        for a, tipo, forma, meta in ((v, "<f4", "VEC3", 34962), (n, "<f4", "VEC3", 34962), (c, "u1", "VEC4", 34962), (f.reshape(-1, 1), "<u4", "SCALAR", 34963)):
            if tipo == "u1":
                a = np.round(np.clip(a, 0, 1) * 255)
            a = np.ascontiguousarray(a, tipo)
            j["bufferViews"].append({"buffer": 0, "byteOffset": len(dati), "byteLength": a.nbytes, "target": meta})
            voce = {"bufferView": len(j["bufferViews"]) - 1, "componentType": {"<u4": 5125, "<f4": 5126, "u1": 5121}[tipo], "count": len(a), "type": forma}
            if tipo == "u1":
                voce["normalized"] = True
            if not chiavi:
                voce.update(min=a.min(0).tolist(), max=a.max(0).tolist())
            j["accessors"].append(voce)
            chiavi.append(len(j["accessors"]) - 1)
            dati += a.tobytes()
        j["meshes"].append({"name": nome, "primitives": [{"attributes": {"POSITION": chiavi[0], "NORMAL": chiavi[1], "COLOR_0": chiavi[2]}, "indices": chiavi[3], "material": materiali.index(materiale)}]})
        j["nodes"].append({"name": nome, "mesh": len(j["meshes"]) - 1})
        j["scenes"][0]["nodes"].append(len(j["nodes"]) - 1)
    j["buffers"] = [{"byteLength": len(dati)}]
    testo = json.dumps(j, separators=(",", ":")).encode()
    testo += b" " * (-len(testo) % 4)
    uscita.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(testo) + len(dati)) + struct.pack("<I4s", len(testo), b"JSON") + testo + struct.pack("<I4s", len(dati), b"BIN\0") + dati)


def colori_dei_modelli():
    """Posizione e colore dei vertici di prati e rupi: la pelle prende la tinta di quelli piu' vicini."""
    presi = {"prato": ([], []), "rupe_fondo": ([], []), "cava": ([], [])}
    for file in ("narrows_riva/riva_porto.glb", *(f"narrows_porto/{n}_terra.glb" for n in ("cava", "corderia", "discesa", "orti", "scaletta", "vedetta"))):
        b = (RADICE / "assets/art/environments" / file).read_bytes()
        lungo = struct.unpack("<I", b[12:16])[0]
        j, dati = json.loads(b[20:20 + lungo]), b[28 + lungo:]

        def leggi(k):
            a = j["accessors"][k]
            s = j["bufferViews"][a["bufferView"]]
            tipo, pieno = {5126: ("<f4", 1), 5123: ("<u2", 65535), 5121: ("u1", 255)}[a["componentType"]]
            largo = {"VEC3": 3, "VEC4": 4}[a["type"]]
            return np.frombuffer(dati, tipo, a["count"] * largo, s.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, largo).astype(float) / pieno

        for m in j["meshes"]:
            for p in m["primitives"]:
                nome = j["materials"][p["material"]]["name"]
                if nome in presi and "COLOR_0" in p["attributes"]:
                    presi[nome][0].append(leggi(p["attributes"]["POSITION"]))
                    presi[nome][1].append(leggi(p["attributes"]["COLOR_0"])[:, :3])
    return {k: (cKDTree(np.concatenate(v)), np.concatenate(c)) for k, (v, c) in presi.items()}


def main(cartella):
    disegno = Disegno(cartella)
    guardo = occhi()
    guardo = np.r_[guardo[disegno.fuori(guardo)], a_guado(disegno)]
    lato = 2 * SCARTO
    m = terra().minkowski_difference(m3.Manifold.cube((lato,) * 3, True)).refine_to_length(MAGLIA).to_mesh()
    pelle = trimesh.Trimesh(np.array(m.vert_properties)[:, :3], np.array(m.tri_verts), process=True)
    print("facce", len(pelle.faces), "occhi", len(guardo), flush=True)
    nuda, vista = scoperte(pelle, disegno, guardo)
    print("pelle", len(pelle.faces), "scoperte", int(nuda.sum()), "visibili", int(vista.sum()), "=", round(float(pelle.area_faces[vista].sum()), 1), "m2", flush=True)
    scelte = allarga(pelle, allarga(pelle, vista, 1) & nuda | vista, 2)

    # ogni vertice: se un foglio c'e', ci passa dietro; se manca, la roccia fa il suo disegno
    v, n = pelle.vertices, pelle.vertex_normals
    usati = np.unique(pelle.faces[scelte])
    t, f = disegno.primo(v[usati] + n[usati] * 0.35, -n[usati])
    dentro = t - 0.35
    onde = 0.10 * onda(v[usati] * (1, 2.2, 1), 1.1, 611) + 0.06 * onda(v[usati], 0.4, 613)
    giu = np.where(dentro < RIENTRO, np.maximum(dentro + DIETRO, 0.02), 0.02 + onde)
    # mai scalini ripidi fra un vertice e l'altro: farebbero schegge
    tutto = np.full(len(v), np.inf)
    tutto[usati] = np.minimum(giu, np.where(n[usati, 1] > 0.7, VICINO + DIETRO, np.inf))
    a, b = pelle.edges_unique[np.isfinite(tutto[pelle.edges_unique]).all(1)].T
    lungo = np.linalg.norm(v[a] - v[b], axis=1)
    for _ in range(4):
        np.minimum.at(tutto, a, tutto[b] + lungo * 2.5)
        np.minimum.at(tutto, b, tutto[a] + lungo * 2.5)
    giu = tutto[usati]
    nuovi = v.copy()
    nuovi[usati] -= n[usati] * giu[:, None]

    # si toglie cio' che spunta davanti al foglio che doveva incrociare
    facce, nf = pelle.faces[scelte], pelle.face_normals[scelte]
    c, angoli = nuovi[facce].mean(1), nuovi[facce]
    sopra = np.zeros(len(facce), int)
    for peso in (0.0, 0.75):
        for i in range(3 if peso else 1):
            q = c * (1 - peso) + angoli[:, i] * peso
            sopra += disegno.primo(q, -nf)[0] < np.where(vista[scelte], 0.3, RIENTRO)
    spunta = sopra > np.where(vista[scelte], 3, 2)
    facce, nf, c = facce[~spunta], nf[~spunta], c[~spunta]
    lontano, quale = cKDTree(disegno.posati).query(c, workers=-1)
    vicino = np.array([e["material"].split(".")[0] for e in disegno.elenco], object)[disegno.posati_di[quale]]
    materiale = np.full(len(facce), "rupe_fondo", object)
    for nome in ("prato", "cava"):
        materiale[(nf[:, 1] > 0.9) & (vicino == nome) & (lontano < 2.5)] = nome
    colori = colori_dei_modelli()
    pezzi = []
    tratto = np.floor(c[:, [0, 2]] / TRATTO).astype(int)
    for nome, nodo in (("rupe_fondo", "rupe_sotto"), ("prato", "prato_sotto"), ("cava", "cava_sotto")):
        for i, qui in enumerate(np.unique(tratto[materiale == nome], axis=0)):
            g = facce[(materiale == nome) & (tratto == qui).all(1)]
            if nome == "prato":
                chi, g = np.unique(g, return_inverse=True)
                p, g = nuovi[chi], g.reshape(-1, 3)
                normali = trimesh.Trimesh(p, g, process=False).vertex_normals
            else:  # roccia a facce spezzate, come le rupi accanto
                p, g = nuovi[g].reshape(-1, 3), np.arange(len(g) * 3).reshape(-1, 3)
                normali = np.repeat(trimesh.Trimesh(p, g, process=False).face_normals, 3, 0)
            albero, tinte = colori[nome]
            tinta = tinte[albero.query(p, k=6, workers=-1)[1]].mean(1)
            pezzi.append((f"{nodo}_{i}", nome, p, normali, np.c_[tinta, np.ones(len(p))], g))
    scrivi(pezzi, USCITA)
    print("triangoli", sum(len(p[5]) for p in pezzi), "pezzi", len(pezzi), "file", USCITA.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
