"""zona_texel.py: dai texel di una texture ai punti del viso, per le correzioni locali di 34 e 35."""
import bpy
import numpy as np


class Viso:
    """Testa di Wren nella forma neutra: punti, triangoli e UV."""

    def __init__(self, blend):
        bpy.ops.wm.open_mainfile(filepath=blend)
        me = bpy.data.objects["wren_testa"].data
        me.calc_loop_triangles()
        base = me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices
        self.co = np.array([v.co for v in base])
        uv = np.zeros(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get("uv", uv)
        self.uv = uv.reshape(-1, 2)
        self.tri = np.array([t.vertices for t in me.loop_triangles])
        self.loop = np.array([t.loops for t in me.loop_triangles])

    def texel(self, triangoli, lato_texture, valori=None):
        """Per i triangoli dati: texel (riga, colonna), punto 3D e, se richiesto, un valore per vertice interpolato."""
        n = lato_texture
        righe, punti, extra = [], [], []
        for t in triangoli:
            p = self.uv[self.loop[t]] * [n, -n] + [0, n] - 0.5
            a, b = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int) + 1
            gx, gy = np.meshgrid(np.arange(a[0], b[0]), np.arange(a[1], b[1]))
            d = np.stack([p[1] - p[0], p[2] - p[0]], 1)
            if abs(np.linalg.det(d)) < 1e-9:
                continue
            w = np.linalg.solve(d, np.stack([gx.ravel() - p[0, 0], gy.ravel() - p[0, 1]]))
            bar = np.stack([1 - w.sum(0), w[0], w[1]], 1)
            ok = (bar > -0.02).all(1)
            righe.append(np.stack([gy.ravel()[ok], gx.ravel()[ok]], 1))
            punti.append(bar[ok] @ self.co[self.tri[t]])
            if valori is not None:
                extra.append(bar[ok] @ valori[self.tri[t]])
        esito = [np.concatenate(righe), np.concatenate(punti)]
        return esito + ([np.concatenate(extra)] if valori is not None else [])
