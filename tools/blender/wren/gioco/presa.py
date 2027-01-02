"""Misura quanto la mano destra di Wren tocca la spada nelle pose scritte da tools/godot/sword_grip.gd.

python presa.py <cartella definitivo> <posa.json> [posa.json ...]

Per ogni posa: spostamento dell'impugnatura, punti della mano a contatto col manico, quanto la pelle entra in manico e guardia (mm),
distanza dell'indice dalla guardia e distanza di ogni polpastrello dal manico (negativa = dentro)."""
import json, os, sys
import numpy as np
import trimesh

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo-nuovo"))
import glb

DITA = ("thumb", "f_index", "f_middle", "f_ring", "f_pinky")
# lungo la lama, in metri nello spazio della spada (origine sotto la guardia)
GUARDIA = 0.045


class Mano:
    def __init__(s, file, nome="wren_mano_dx"):
        q = glb.pezzi(file)[nome]
        j, d = glb.apri(file)
        e = q["parti"][0]
        s.ossa, s.X, s.i = q["ossa"], np.c_[e["POSITION"], np.ones(len(e["POSITION"]))], e["i"]
        s.J, s.W = e["JOINTS_0"].astype(int), e["WEIGHTS_0"].astype(float)
        s.W /= s.W.sum(1, keepdims=True)
        sk = next(j["skins"][n["skin"]] for n in j["nodes"] if n.get("name") == nome)
        s.B = glb.leggi(j, d, sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        s.P = np.zeros((len(s.X), len(s.ossa)))
        np.add.at(s.P, (np.arange(len(s.X))[:, None], s.J), s.W)

    def posa(s, p):
        M = np.stack([np.array(p[n]) for n in s.ossa]) @ s.B
        return np.einsum("vk,vkij,vj->vi", s.W, M[s.J], s.X)[:, :3]

    def zona(s, *inizi):
        """peso di un gruppo di ossa su ogni punto"""
        return s.P[:, [i for i, n in enumerate(s.ossa) if n.startswith(inizi) and ".R" in n]].sum(1)


def spada(cartella):
    e = glb.pezzi(f"{cartella}/spada/wpn_wren_sword.glb")["WrenSword"]["parti"][0]
    m = trimesh.Trimesh(e["POSITION"], e["i"], process=False)
    m.merge_vertices(merge_tex=True, merge_norm=True)
    return m


class Campo:
    """Distanza con segno dalla spada, pezzo per pezzo (manico, guardia, pomo, lama, corde): dove due pezzi si infilano vale il piu' profondo."""
    def __init__(s, m, passo=0.0015):
        from scipy.ndimage import map_coordinates
        from scipy.spatial import cKDTree
        s.leggi = map_coordinates
        s.a, s.passo = np.array([-.07, -.20, -.045]), passo
        n = np.ceil(np.array([.14, .31, .09]) / passo).astype(int)
        g = s.a + np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1).reshape(-1, 3) * passo
        D = np.full(len(g), .03)
        for q in m.split(only_watertight=False):
            if len(q.faces) < 4:
                continue
            x, f = trimesh.sample.sample_surface_even(q, 60000, seed=1) if q.area > 2e-3 else trimesh.sample.sample_surface(q, 20000, seed=1)
            v = np.where(((g > q.bounds[0] - .03) & (g < q.bounds[1] + .03)).all(1))[0]
            d, i = cKDTree(x).query(g[v], workers=-1)
            # i pezzi sono aperti dove entrano uno nell'altro: dentro vale solo entro il loro ingombro e il loro spessore
            giu = (((g[v] - x[i]) * q.face_normals[f[i]]).sum(1) < 0) & (d <= np.ptp(q.bounds, 0).min() / 2) & ((g[v] >= q.bounds[0]) & (g[v] <= q.bounds[1])).all(1)
            D[v] = np.minimum(D[v], np.where(giu, -d, d))
        s.D = D.reshape(n)

    def __call__(s, X):
        return s.leggi(s.D, ((X - s.a) / s.passo).T, order=1, mode="nearest")


def nello_spazio_della_spada(X, p):
    return (np.c_[X, np.ones(len(X))] @ np.linalg.inv(np.array(p["sword"])).T)[:, :3]


def misura(mano, campo, p):
    k = np.linalg.norm(np.array(p["sword"])[:3, 1])
    X = nello_spazio_della_spada(mano.posa(p), p)
    D = campo(X) * 1000 * k
    manico = X[:, 1] < GUARDIA
    r = dict(tocca=int((np.abs(D[manico]) < 1.5).sum()), manico=min(D[manico].min(), 0), guardia=min(D[~manico].min(), 0) if (~manico).any() else 0,
             oltre=int((D < -2).sum()), sopra=X[mano.zona("DEF-f_index") > .6][:, 1].max() * 1000 * k)
    r["dita"] = {d: round(float(np.percentile(D[mano.zona(f"DEF-{d}.03") > .6], 10)), 1) for d in DITA}
    return r


if __name__ == "__main__":
    mano, campo = Mano(sys.argv[1] + "/wren_intero.glb"), Campo(spada(sys.argv[1]))
    for f in sys.argv[2:]:
        p = json.load(open(f))
        r = misura(mano, campo, p)
        print(f"{os.path.basename(f)[:-5]:14s} {p['clip']:14s} abbassata {p['lowered']:.2f} | a contatto {r['tocca']:4d} | dentro: manico {r['manico']:6.1f} guardia {r['guardia']:6.1f} mm,"
              f" punti oltre 2 mm {r['oltre']:4d} | indice fino a {r['sopra']:6.1f} mm | punte {r['dita']}")
