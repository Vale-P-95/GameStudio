"""Posizione 3D e normale di ogni texel di un GLB, per ritoccare la texture cotta ragionando in coordinate del modello.

Uso tipico (fuori da Blender, con trimesh, numpy e opencv):

    from texel import Texel
    t = Texel("creatura.glb", 4096)
    C = immagine[t.yy, t.xx]          # colori dei texel coperti
    piede = t.P[:, 1] < .05           # glTF: y in alto, z davanti
    immagine[t.yy, t.xx] = nuovo
    immagine = t.riempi(immagine)     # spazio tra le isole: niente puntini neri nei LOD
"""
import cv2
import numpy as np
import trimesh

FUORI = -9.0


class Texel:
    """Raster delle isole UV con un margine di `margine` pixel fuori dal bordo."""

    def __init__(self, glb, lato, margine=3):
        self.mesh = g = max(trimesh.load(glb).geometry.values(), key=lambda m: len(m.faces))
        t3, vn = g.vertices[g.faces], g.vertex_normals[g.faces]
        uv = g.visual.uv[g.faces]
        self.lato = lato
        pos = np.zeros((lato, lato, 3), np.float32)
        nor = np.zeros((lato, lato, 3), np.float32)
        ok = np.full((lato, lato), FUORI, np.float32)
        fac = np.zeros((lato, lato), np.int32)
        q = np.stack([uv[..., 0] * lato - .5, (1 - uv[..., 1]) * lato - .5], -1)
        for f in range(len(t3)):
            p = q[f]
            x0, y0 = np.maximum(np.floor(p.min(0) - margine), 0).astype(int)
            x1, y1 = np.minimum(np.ceil(p.max(0) + margine), lato - 1).astype(int)
            d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
            if abs(d) < 1e-9:
                continue
            x, y = np.arange(x0, x1 + 1) - p[0, 0], (np.arange(y0, y1 + 1) - p[0, 1])[:, None]
            b1 = (x * (p[2, 1] - p[0, 1]) - y * (p[2, 0] - p[0, 0])) / d
            b2 = (y * (p[1, 0] - p[0, 0]) - x * (p[1, 1] - p[0, 1])) / d
            b0 = 1 - b1 - b2
            # distanza in pixel dal bordo del triangolo, negativa fuori
            spigolo = max(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[0]), np.linalg.norm(p[2] - p[1]))
            m = np.minimum(np.minimum(np.minimum(b0, b1), b2) * abs(d) / max(spigolo, 1e-6), 0)
            s = np.s_[y0 : y1 + 1, x0 : x1 + 1]
            k = (m > -margine) & (m > ok[s])
            if not k.any():
                continue
            b = np.stack([b0, b1, b2], -1)[k]
            ok[s][k] = m[k]
            fac[s][k] = f
            pos[s][k], nor[s][k] = b @ t3[f], b @ vn[f]
        self.coperto = ok > FUORI
        self.yy, self.xx = np.nonzero(self.coperto)
        self.P = pos[self.yy, self.xx]
        self.F = fac[self.yy, self.xx]  # triangolo di ogni texel
        self.N = nor[self.yy, self.xx]
        self.N /= np.linalg.norm(self.N, axis=1, keepdims=True) + 1e-9

    def riempi(self, im):
        """Dà ai texel vuoti il colore del texel coperto più vicino."""
        vuoto = (~self.coperto).astype(np.uint8)
        _, idx = cv2.distanceTransformWithLabels(vuoto, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        vic = np.zeros(idx.max() + 1, int)
        vic[idx[self.yy, self.xx]] = np.arange(len(self.yy))
        return im[self.yy[vic[idx]], self.xx[vic[idx]]]

    def davanti(self, xy, z, passo=1 / 900, gioco=0.008):
        """Texel visti per primi lungo z crescente: `xy` e `z` in frazioni dell'altezza, come `passo` e `gioco`."""
        c = np.round(xy / passo).astype(int)
        c -= c.min(0)
        fondo = np.full(c.max(0) + 1, -np.inf, np.float32)
        np.maximum.at(fondo, (c[:, 0], c[:, 1]), z)
        fondo = cv2.dilate(fondo, np.ones((3, 3)))
        return z > fondo[c[:, 0], c[:, 1]] - gioco


def liscio(v, a, b):
    """Passaggio morbido da 0 (v = a) a 1 (v = b)."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def in_registro(rend, vista, morbido=6):
    """Porta la vista della tavola sul render della base: scala e centro della sagoma, poi flusso ottico denso.

    `morbido` (pixel) è quanto si liscia il flusso: sale quando le trame (legno, vimini, lana) escono ondulate.
    """
    a, v = cv2.imread(rend), cv2.imread(vista)

    def riquadro(q):
        s = (np.abs(q.astype(int) - q[5, 5]).max(2) > 14).astype(np.uint8)
        yy, xx = np.nonzero(cv2.morphologyEx(s, cv2.MORPH_OPEN, np.ones((5, 5))))
        return xx.min(), xx.max(), yy.min(), yy.max()

    ra, rv = riquadro(a), riquadro(v)
    s = (ra[3] - ra[2]) / (rv[3] - rv[2])
    sposta = np.float32([[s, 0, (ra[0] + ra[1]) / 2 - s * (rv[0] + rv[1]) / 2], [0, s, ra[2] - s * rv[2]]])
    v = cv2.warpAffine(v, sposta, a.shape[1::-1], flags=cv2.INTER_CUBIC, borderValue=v[5, 5].tolist())
    grigio = lambda q: cv2.GaussianBlur(cv2.cvtColor(q, cv2.COLOR_BGR2GRAY), (0, 0), 2)  # noqa: E731
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(2)
    dis.setVariationalRefinementAlpha(40)
    f = cv2.GaussianBlur(dis.calc(grigio(a), grigio(v), None), (0, 0), morbido)
    yy, xx = np.mgrid[: a.shape[0], : a.shape[1]].astype(np.float32)
    return cv2.remap(v, xx + f[..., 0], yy + f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)[..., ::-1].astype(np.float32)
