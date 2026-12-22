"""Porta sul modello il disegno dei vestiti e degli oggetti dipinto nella tavola multivista, senza toccare il volto.

La base image-to-3D ha i colori giusti ma stoffe, legno e vimini quasi lisci. Qui ogni vista della tavola va in registro sul render
piatto della base e dà ai texel che guardano quella vista il suo disegno: venature, cuciture, trama, fili di contorno. Le ombre larghe
dipinte nella tavola non passano: la luminosità media resta quella della base. I texel che nessuna vista copre (sotto, dentro, dietro
le pieghe) prendono solo lo stesso cambio di tinta, imparato colore per colore dai texel coperti.

    from tavola import Tavola
    tv = Tavola("corpo.glb", "BC.png", {"fronte": (rend, vista), "retro": (rend, vista), "destra": (rend, vista), "sinistra": (rend, vista)})
    tv.dipingi(dove)                 # dove: peso 0-1 per texel, 0 sul volto
    tv.tinta(quanto)                 # quanto: 0-1 per texel
    tv.salva("BC_out.png")
    tv.rilievo("N.png", "N_out.png")

Render e viste: ortografici, quadrati, figura alta 1800 px su 2048, solo colore (`review_render` o equivalente).
"""
import cv2
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from texel import Texel, in_registro, liscio

# vista: (asse che va a destra nell'immagine, asse che guarda la camera), glTF: x = sinistra della creatura, y alto, z davanti
VISTE = {"fronte": ((0, 1), (2, 1)), "retro": ((0, -1), (2, -1)), "sinistra": ((2, -1), (0, 1)), "destra": ((2, 1), (0, -1))}


def basso(im, sagoma, s):
    """Media larga dentro la sagoma, senza farci entrare il fondo."""
    p = cv2.GaussianBlur(sagoma.astype(np.float32), (0, 0), s) + 1e-3
    return cv2.GaussianBlur(im * sagoma[..., None], (0, 0), s) / p[..., None]


class Tavola:
    def __init__(self, glb, bc, viste, morbido=22, largo=45, lato_figura=1800, tono=0.8):
        self.im = cv2.imread(bc)[..., ::-1].astype(np.float32)
        self.t = t = Texel(glb, self.im.shape[0])
        b = t.mesh.bounds
        H = b[1, 1] - b[0, 1]
        self.P = (t.P - [(b[0, 0] + b[1, 0]) / 2, b[0, 1], (b[0, 2] + b[1, 2]) / 2]) / H
        self.C0 = self.im[t.yy, t.xx]
        self.C = self.C0.copy()
        self.viste = {}
        for nome, (rend, vista) in viste.items():
            r = cv2.imread(str(rend))[..., ::-1].astype(np.float32)
            v = in_registro(str(rend), str(vista), morbido)
            sr, sv = (np.abs(q - q[5, 5]).max(2) > 14 for q in (r, v))
            lr, lv = basso(r, sr, largo).mean(2), basso(v, sv, largo).mean(2)
            v = v * (np.clip(lr / np.maximum(lv, 8), 0.5, 2) ** tono)[..., None]
            dentro = cv2.GaussianBlur(cv2.erode((sr & sv).astype(np.uint8), np.ones((9, 9))).astype(np.float32), (0, 0), 2)
            (a, sa), (c, sc) = VISTE[nome]
            centro = (np.nonzero(sr.any(0))[0][[0, -1]].sum()) / 2
            px = centro + sa * self.P[:, a] * lato_figura
            py = r.shape[0] / 2 - 0.5 - (self.P[:, 1] - 0.5) * lato_figura
            prendi = lambda q, o=1: map_coordinates(q, [py, px], order=o, mode="nearest")  # noqa: E731, B023
            V = np.stack([prendi(v[..., i]) for i in range(3)], 1)
            visto = t.davanti(self.P[:, [a, 1]] * [sa, 1], sc * self.P[:, c])
            self.viste[nome] = V, visto * prendi(dentro) * liscio(sc * t.N[:, c], 0.30, 0.62)

    def dipingi(self, dove, solo=None, forza=1.0):
        """Somma pesata delle viste: vince quella che guarda il texel più di fronte."""
        nomi = solo or list(self.viste)
        W = np.stack([self.viste[n][1] ** 2 for n in nomi])
        tot = W.sum(0)
        V = sum(w[:, None] * self.viste[n][0] for w, n in zip(W, nomi)) / np.maximum(tot, 1e-6)[:, None]
        k = np.clip(np.stack([self.viste[n][1] for n in nomi]).max(0), 0, 1) * dove * forza
        self.C = self.C * (1 - k[:, None]) + V * k[:, None]
        self.V, self.k = V, k
        return k

    def tinta(self, quanto, gruppi=18, seme=3):
        """Impara base -> tavola sui texel coperti, un guadagno per gruppo di colore, e lo applica dove la tavola non arriva."""
        ok = np.nonzero(np.clip(np.stack([v[1] for v in self.viste.values()]).max(0), 0, 1) > 0.9)[0]
        caso = np.random.default_rng(seme)
        ok = caso.choice(ok, min(len(ok), 60000), replace=False)
        W = np.stack([v[1][ok] for v in self.viste.values()]).argmax(0)
        V = np.stack([v[0][ok] for v in self.viste.values()])[W, np.arange(len(ok))]
        B = self.C0[ok]
        cv2.setRNGSeed(seme)
        _, et, cen = cv2.kmeans(B, gruppi, None, (3, 40, 0.5), 3, cv2.KMEANS_PP_CENTERS)
        g = np.stack([np.clip(np.median((V[et[:, 0] == i] + 4) / (B[et[:, 0] == i] + 4), 0), 0.6, 1.5) for i in range(gruppi)])
        d = np.stack([((self.C0 - c) ** 2).sum(1) for c in cen], 1)
        w = np.exp(-(d - d.min(1, keepdims=True)) / (2 * 14**2))
        G = (w @ g) / w.sum(1, keepdims=True)
        q = np.asarray(quanto, np.float32) * (1 - np.clip(self.k, 0, 1))
        self.C = self.C + q[:, None] * self.C0 * (G - 1)
        return cen, g

    def giunta(self, quota, dove, sfuma=0.04, settori=24):
        """Toglie il gradino di colore orizzontale che la base lascia a una certa altezza: ogni settore misura il suo salto e i due
        lati si vengono incontro, sfumando in `sfuma` altezze."""
        x, y = self.P[:, 0], self.P[:, 1]
        a, b = x[dove].min(), x[dove].max()
        posto = ((x - a) / (b - a) * settori - 0.5).clip(0, settori - 1)
        quale = posto.round().astype(int)
        for verso in (1, -1):
            q = dove & (self.t.N[:, 2] * verso > 0)
            su, giu = q & (y > quota + 0.0004) & (y < quota + 0.003), q & (y < quota - 0.0004) & (y > quota - 0.003)
            salti = np.zeros((settori, 3))
            for i in range(settori):
                u, g = su & (quale == i), giu & (quale == i)
                if u.sum() > 40 and g.sum() > 40:
                    salti[i] = np.median(self.C[u], 0) - np.median(self.C[g], 0)
            salto = np.stack([np.interp(posto, np.arange(settori), cv2.blur(salti[:, c : c + 1], (1, 3))[:, 0]) for c in range(3)], 1)
            lato = np.tanh((y - quota) / 0.0002) * np.exp(-np.abs(y - quota) / sfuma) * q
            self.C = self.C - 0.5 * lato[:, None] * salto

    def giunta_vicina(self, quota, dove, sfuma=0.02, raggio=0.006):
        """Come `giunta`, ma il salto si misura punto per punto sulla superficie vicina: serve quando ciuffi o foglie accanto
        hanno gradini diversi."""
        y, N = self.P[:, 1], self.t.N
        punti = np.column_stack([self.P[:, 0], self.P[:, 2], N * 0.006])       # stessa colonna e stessa faccia del ciuffo
        lato = {}
        for v in (1, -1):
            d = (y - quota) * v
            q = np.flatnonzero(dove & (d > 0.0006) & (d < 0.0035))
            q = q[:: max(1, len(q) // 60000)]
            lato[v] = cKDTree(punti[q]), self.C[q]
        qui = np.flatnonzero(dove & (np.abs(y - quota) < 4 * sfuma))
        medie = []
        for v in (1, -1):
            albero, colori = lato[v]
            dist, i = albero.query(punti[qui], k=24, workers=-1)
            w = np.exp(-((dist / raggio) ** 2)) + 1e-9
            medie.append(((colori[i] * w[..., None]).sum(1) / w.sum(1, keepdims=True), dist[:, 0]))
        fidato = np.exp(-((np.maximum(medie[0][1], medie[1][1]) / (2 * raggio)) ** 2))
        d = y[qui] - quota
        peso = np.tanh(d / 0.0002) * np.exp(-np.abs(d) / sfuma) * fidato
        self.C[qui] -= 0.5 * peso[:, None] * (medie[0][0] - medie[1][0])

    def leviga(self, dove, raggio, vicini=48, campioni=60000):
        """Media dei colori sulla superficie vicina, dove `dove` (0-1) lo chiede: toglie bordi sgranati di ombre dipinte."""
        zona = np.flatnonzero(dove > 0.01)
        punti = np.column_stack([self.P, self.t.N * raggio * 0.8])
        q = zona[:: max(1, len(zona) // campioni)]
        dist, i = cKDTree(punti[q]).query(punti[zona], k=vicini, workers=-1)
        w = np.exp(-((dist / raggio) ** 2)) + 1e-9
        media = (self.C[q][i] * w[..., None]).sum(1) / w.sum(1, keepdims=True)
        self.C[zona] += (media - self.C[zona]) * dove[zona, None]

    def rilievo(self, n_in, n_out, forza=2.0, dove=1.0):
        """Aggiunge alla mappa delle normali (convenzione OpenGL) il rilievo del disegno portato dalla tavola: scuro = incavo."""
        t = self.t
        k = np.zeros(self.im.shape[:2], np.float32)
        k[t.yy, t.xx] = np.clip(self.k, 0, 1) * dove
        k = cv2.erode(k, np.ones((5, 5)))
        out = self.im.copy()
        out[t.yy, t.xx] = self.C
        luce = np.log(t.riempi(out).clip(6, 255).mean(2))
        h = cv2.GaussianBlur(luce, (0, 0), 1.2) - cv2.GaussianBlur(luce, (0, 0), 14)
        gy, gx = np.gradient(np.clip(h, -0.5, 0.35))
        n = cv2.imread(n_in)[..., ::-1].astype(np.float32) / 127.5 - 1
        n[..., 0] -= gx * forza * k
        n[..., 1] += gy * forza * k
        n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-6
        cv2.imwrite(n_out, ((n + 1) * 127.5).clip(0, 255)[..., ::-1].astype(np.uint8))

    def salva(self, uscita):
        t = self.t
        out = self.im.copy()
        out[t.yy, t.xx] = self.C.clip(0, 255)
        out = t.riempi(out)
        cv2.imwrite(str(uscita), out[..., ::-1].astype(np.uint8))
        return out
