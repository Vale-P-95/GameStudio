"""I vuoti del terreno visti dagli occhi di Wren: sguardi che entrano nella roccia piena e non trovano niente di disegnato.

    godot --headless --path . res://tools/godot/harbour_surfaces.tscn -- CARTELLA     (che cosa si disegna)
    python3 vuoti.py CARTELLA [quanti gruppi]                                          (trimesh embreex manifold3d scipy; un minuto)

Le forme grigie sono piene e dicono dove c'e' terra. Da tremila punti a cui si arriva a piedi, o a guado, partono settecento sguardi: uno
che entra in una forma grigia e per altri OLTRE metri non incontra nessun foglio e' un vuoto possibile. Chi guarda una rupe di striscio fa la
stessa cosa senza che manchi niente: i gruppi sono un elenco di posti da guardare, non il conto dei difetti. I primi si guardano uno per uno.
Qui stanno anche le misure che servono a raccordi.py.
"""
import json
import re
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
# le forme grigie che sono terra piena (il resto e' arredo, case, barche)
TERRA = re.compile(
    r"^(rupe|riempimento|Piano della|Pianerottolo|Uscita|Testa della [rds]|Strada della cava|Pineta|Salita alla|fronte|ciglio|[cC]engia|pendio|muretto del piazz"
    r"|fondo della cava|piazz|Piazzale|scivolo|Terrazza|Banchina|contraff|Discesa|Ripiano|sperone|Rampa|Rimessa delle barche pav|Locanda pav|Veleria pav|raccordo|arco"
    r"|spalla|Spalla|parete della cant|roccia della cant|pilastro della cant|gradino della bocca|Alta, |Case, )"
)
LEVANTE = ((46, 92, 1.5), (-12, 8, 1.5))  # il fondale ai piedi della cava, dove Wren arriva a guado (x, z, passo)
GIU = 5.0  # di quanto la roccia continua sotto le forme grigie (m)
NON_COPRE = ("ciottolo", "corda")
OCCHI, SGUARDI = 3000, 700
NUCLEO = 0.25  # la roccia piena comincia appena dentro la forma grigia (m)
LONTANO = 45.0  # un vuoto piu' lontano di cosi' non si nota (m)
OLTRE = 12.0  # (m)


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
        via = [i for i, e in enumerate(self.elenco) if e["material"].startswith(NON_COPRE) or e["name"].startswith("raccordi/")]
        tieni = ~np.isin(chi, via)
        self.q, self.chi = q[tieni], chi[tieni]
        self.maglia = trimesh.Trimesh(self.q.reshape(-1, 3), np.arange(len(self.q) * 3).reshape(-1, 3), process=False)
        self.davanti = -self.maglia.face_normals  # Godot gira le facce al contrario di trimesh
        self.raggi = RayMeshIntersector(self.maglia)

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


def ritirata(quanto):
    """La terra piena, di `quanto` metri piu' dentro su ogni lato."""
    return terra().minkowski_difference(m3.Manifold.cube((2 * quanto,) * 3, True))


def main(cartella, righe):
    disegno, caso = Disegno(cartella), np.random.default_rng(1)
    guardo = occhi()
    guardo = np.r_[guardo[disegno.fuori(guardo)], a_guado(disegno)]
    o = np.repeat(guardo[caso.permutation(len(guardo))[:OCCHI]], SGUARDI, 0)
    d = caso.normal(size=o.shape) * (1, 0.6, 1) - (0, 0.15, 0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    m = ritirata(NUCLEO).to_mesh()
    nucleo = trimesh.Trimesh(np.array(m.vert_properties)[:, :3], np.array(m.tri_verts), process=False)
    tri, i = RayMeshIntersector(nucleo).intersects_id(o, d, multiple_hits=False)
    n = nucleo.face_normals[tri]
    verso = (n * d[i]).sum(1)
    entra = ((nucleo.triangles[tri][:, 0] - o[i]) * n).sum(1) / np.where(np.abs(verso) < 1e-9, 1e-9, verso)
    ok = (verso < 0) & (entra < LONTANO)
    o, d, entra = o[i[ok]], d[i[ok]], entra[ok]
    passa = disegno.primo(o, d)[0] > entra + OLTRE
    p, da = (o + d * entra[:, None])[passa], o[passa]
    print("sguardi", OCCHI * SGUARDI, "passano", len(p))
    gruppo = connected_components(cKDTree(p).sparse_distance_matrix(cKDTree(p), 0.8))[1]
    quanti = np.bincount(gruppo)
    for g in np.argsort(-quanti)[:righe]:
        k = gruppo == g
        print(f"{quanti[g]:5d}  da {p[k].min(0).round(1)} a {p[k].max(0).round(1)}  visto da {da[k][np.argmin(entra[passa][k])].round(1)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 20)
