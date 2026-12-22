"""Pulizia della geometria di un GLB già cotto: distende i triangoli piegati e liscia una zona, senza toccare UV e texture.

La riduzione dei poligoni lascia a volte triangoli rovesciati, che da vicino sembrano segni scuri (sotto l'angolo della bocca
delle Fate). Qui i vertici di quei triangoli si spostano verso la media dei vicini finché la faccia torna dritta.

Uso: python pieghe.py modello.glb uscita.glb
Da script:
    g = Glb("modello.glb"); g.liscia(peso, giri=80); g.distendi(); g.salva("uscita.glb")
"""

import json
import struct
import sys

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

TIPI = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
COMPONENTI = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


class Glb:
    """Una mesh con una sola primitiva; `v` sono i vertici saldati, `di` porta dai vertici del file a quelli saldati."""

    def __init__(self, percorso):
        dati = open(percorso, "rb").read()
        n = struct.unpack("<I", dati[12:16])[0]
        self.j, self.bin = json.loads(dati[20 : 20 + n]), bytearray(dati[28 + n :])
        if len(self.j["meshes"]) != 1 or len(self.j["meshes"][0]["primitives"]) != 1:
            raise ValueError("serve una mesh con una sola primitiva")
        self.prim = self.j["meshes"][0]["primitives"][0]
        self.pos = self._vista(self.prim["attributes"]["POSITION"])
        self.nor = self._vista(self.prim["attributes"]["NORMAL"])
        self.uv = self._vista(self.prim["attributes"]["TEXCOORD_0"])
        self.facce = facce = self._vista(self.prim["indices"]).reshape(-1, 3).astype(int)
        chiave = np.round(self.pos.astype(float) / np.ptp(self.pos[:, 1]), 6)
        _, primo, self.di = np.unique(chiave, axis=0, return_index=True, return_inverse=True)
        self.di = self.di.ravel()
        self.v = self.pos[primo].astype(float)
        self.primo = primo
        self.f = self.di[facce]
        self.originali = self.v.copy()
        i = np.concatenate([self.f[:, a] for a in (0, 1, 2, 1, 2, 0)])
        k = np.concatenate([self.f[:, a] for a in (1, 2, 0, 0, 1, 2)])
        m = coo_matrix((np.ones(len(i)), (i, k)), shape=(len(self.v),) * 2).tocsr()
        m.data[:] = 1
        m.setdiag(0)
        m.eliminate_zeros()
        self.media = diags(1 / np.maximum(np.asarray(m.sum(1)).ravel(), 1)) @ m

    def _vista(self, i):
        a = self.j["accessors"][i]
        b = self.j["bufferViews"][a["bufferView"]]
        if b.get("byteStride"):
            raise ValueError("attributi intrecciati non gestiti")
        c = COMPONENTI[a["type"]]
        inizio = b.get("byteOffset", 0) + a.get("byteOffset", 0)
        v = np.frombuffer(self.bin, TIPI[a["componentType"]], a["count"] * c, inizio)
        return v.reshape(-1, c) if c > 1 else v

    def normali(self):
        """Normali dei triangoli (lunghe quanto il doppio dell'area) e dei vertici, pesate con l'area."""
        t = self.v[self.f]
        nf = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        nv = np.zeros_like(self.v)
        for a in range(3):
            np.add.at(nv, self.f[:, a], nf)
        return nf, nv / (np.linalg.norm(nv, axis=1, keepdims=True) + 1e-30)

    def piegate(self, soglia=0.1):
        nf, nv = self.normali()
        lung = np.linalg.norm(nf, axis=1)
        area = lung / np.ptp(self.originali[:, 1]) ** 2 / 2
        return np.nonzero((np.einsum("ij,ij->i", nf, nv[self.f].mean(1)) < soglia * lung) & (area > 1e-8))[0]

    def distendi(self, giri=60):
        """Restituisce quante facce erano piegate prima e quante ne restano."""
        prima = self.piegate()
        migliore, quante = self.v.copy(), len(prima)
        for _ in range(giri):
            k = np.unique(self.f[self.piegate()])
            if not len(k):
                break
            self.v[k] += 0.5 * ((self.media @ self.v)[k] - self.v[k])
            resto = len(self.piegate())
            if resto < quante:
                migliore, quante = self.v.copy(), resto
        self.v = migliore
        return len(prima), quante

    def liscia(self, peso, giri=80, lam=0.5, mu=-0.52):
        """Taubin: toglie i rilievi piccoli senza sgonfiare il volume; `peso` (0..1) per vertice saldato."""
        for _ in range(giri):
            for passo in (lam, mu):
                self.v += passo * peso[:, None] * (self.media @ self.v - self.v)

    def salda(self, maschera, distanza):
        """Unisce i vertici della maschera più vicini di `distanza` (in altezze) ed elimina le facce che si chiudono."""
        k = np.nonzero(maschera)[0]
        coppie = cKDTree(self.v[k]).query_pairs(distanza * np.ptp(self.originali[:, 1]), output_type="ndarray")
        grafo = coo_matrix((np.ones(len(coppie)), coppie.T), shape=(len(k),) * 2)
        _, gruppo = connected_components(grafo, directed=False)
        rappresentante = np.zeros(gruppo.max() + 1, int)
        rappresentante[gruppo[::-1]] = k[::-1]
        nuovo = np.arange(len(self.v))
        nuovo[k] = rappresentante[gruppo]
        self.v = self.v[nuovo]
        f = nuovo[self.f]
        buone = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
        # due facce sugli stessi tre vertici sono una tasca rimasta chiusa: via entrambe
        _, terna, volte = np.unique(np.sort(f, axis=1), axis=0, return_inverse=True, return_counts=True)
        buone &= volte[terna.ravel()] == 1
        a = self.j["accessors"][self.prim["indices"]]
        inizio = self.j["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
        # i vertici uniti restano doppi nel file (hanno UV diverse) ma nello stesso punto e con la stessa normale
        self.f, self.facce, self.di = f[buone], self.facce[buone], nuovo[self.di]
        dati = self.facce.astype(TIPI[a["componentType"]]).tobytes()
        self.bin = self.bin[:inizio] + dati + self.bin[inizio + len(dati) :]
        a["count"] = self.facce.size
        a.pop("min", None)
        a.pop("max", None)
        return int((~buone).sum())

    def salva(self, percorso):
        mossi = np.linalg.norm(self.v - self.originali, axis=1) > 1e-7 * np.ptp(self.originali[:, 1])
        vicini = mossi | (self.media @ mossi.astype(float) > 0)
        _, nv = self.normali()
        a = self.j["accessors"][self.prim["attributes"]["POSITION"]]
        pos, nor = self.pos.copy(), self.nor.copy()
        pos[mossi[self.di]] = self.v[self.di][mossi[self.di]]
        nor[vicini[self.di]] = nv[self.di][vicini[self.di]]
        for i, v in ((self.prim["attributes"]["POSITION"], pos), (self.prim["attributes"]["NORMAL"], nor)):
            acc = self.j["accessors"][i]
            inizio = self.j["bufferViews"][acc["bufferView"]].get("byteOffset", 0) + acc.get("byteOffset", 0)
            dati = v.astype("<f4").tobytes()
            # copia: le viste numpy tengono bloccato il buffer originale
            self.bin = self.bin[:inizio] + dati + self.bin[inizio + len(dati) :]
        a["min"], a["max"] = pos.min(0).tolist(), pos.max(0).tolist()
        testo = json.dumps(self.j, separators=(",", ":")).encode()
        testo += b" " * (-len(testo) % 4)
        with open(percorso, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(testo) + len(self.bin)))
            f.write(struct.pack("<I4s", len(testo), b"JSON") + testo + struct.pack("<I4s", len(self.bin), b"BIN\0") + self.bin)
        return int(mossi.sum())


if __name__ == "__main__":
    g = Glb(sys.argv[1])
    prima, dopo = g.distendi()
    print("RESULT facce piegate", prima, "->", dopo, "vertici spostati", g.salva(sys.argv[2]))
