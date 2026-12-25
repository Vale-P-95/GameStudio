"""Scena sintetica con forma analitica e raggi esatti (scatole, ellissoidi, tronchi) + suolo a passo 0,25 m."""
import numpy as np
AZ = 37.0


class Scene:
    def __init__(s, hills=True, seed=3):
        r = np.random.default_rng(seed)
        s.hills = hills
        c, k = np.cos(np.radians(AZ)), np.sin(np.radians(AZ))
        s.ax = (c, k)
        s.boxes, s.crowns, s.trunks = [], [], []
        for _ in range(9):   # case: centro x,z  semilati  altezza  angolo
            x, z = r.uniform(-95, 95, 2)
            s.boxes.append((x, z, r.uniform(3, 6), r.uniform(3, 5), r.uniform(5, 9), r.uniform(0, np.pi)))
        for _ in range(38):  # alberi: chioma ellissoidale staccata da terra + tronco
            x, z = r.uniform(-110, 110, 2)
            R, h = r.uniform(2.5, 5), r.uniform(1.8, 3)
            under = r.uniform(2.5, 4)
            y = s.ground(x, z)
            s.crowns.append((x, y + under + h, z, R, h))
            s.trunks.append((x, z, .25, y, y + under + h))

    def ground(s, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float)
        if not s.hills:
            return np.zeros(np.broadcast(x, z).shape)
        t = x * s.ax[0] + z * s.ax[1]
        w = -x * s.ax[1] + z * s.ax[0]
        return (35 * np.exp(-((t - 150) / 25) ** 2) * (.8 + .2 * np.sin(w / 23))
                + 2.2 * np.sin(x / 31) * np.cos(z / 27) + .5 * np.sin(x / 9 + z / 13))

    # -- triangoli per il campionamento
    def meshes(s):
        for x, z, a, b, h, ang in s.boxes:
            y0 = float(s.ground(x, z)) - .5
            c, k = np.cos(ang), np.sin(ang)
            v = np.array([[(X*a)*c - (Z*b)*k + x, Y, (X*a)*k + (Z*b)*c + z] for Y in (y0, y0 + h + .5)
                          for X, Z in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            q = [(0,1,2,3), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)]
            yield np.array([v[list(t)] for p in q for t in ((p[0], p[1], p[2]), (p[0], p[2], p[3]))]), False
        for (x, y, z, R, h), tr in zip(s.crowns, s.trunks):
            th = np.linspace(0, np.pi, 9); ph = np.linspace(0, 2*np.pi, 17)
            P = lambda i, j: (x + R*np.sin(th[i])*np.cos(ph[j]), y + h*np.cos(th[i]), z + R*np.sin(th[i])*np.sin(ph[j]))
            f = []
            for i in range(8):
                for j in range(16):
                    f += [(P(i, j), P(i+1, j), P(i+1, j+1)), (P(i, j), P(i+1, j+1), P(i, j+1))]
            q = np.linspace(0, 2*np.pi, 9)
            for j in range(8):
                A = [(x + .25*np.cos(q[j+o]), yy, z + .25*np.sin(q[j+o])) for yy in (tr[3], tr[4]) for o in (0, 1)]
                f += [(A[0], A[1], A[3]), (A[0], A[3], A[2])]
            yield np.array(f), True

    def shadow(s, px, py, pz, sx, sz, tan, parts="gbct"):
        """1 dove il raggio verso (sx,tan,sz) colpisce qualcosa. Restituisce anche la parte: g suolo, b case, c chiome, t tronchi"""
        hit = {p: np.zeros(px.shape, bool) for p in "gbct"}
        if "g" in parts and s.hills:
            t = .25
            while t < 330:
                live = ~hit["g"] & (py + t * tan < 38)
                if not live.any():
                    break
                hit["g"][live] |= s.ground(px[live] + sx*t, pz[live] + sz*t) > py[live] + t*tan + 1e-4
                t += .25 if t < 40 else .5
        if "b" in parts:
            for x, z, a, b, h, ang in s.boxes:
                c, k = np.cos(ang), np.sin(ang)
                ox, oz = (px-x)*c + (pz-z)*k, -(px-x)*k + (pz-z)*c
                dx, dz = sx*c + sz*k, -sx*k + sz*c
                t1, t2 = (-a-ox)/dx, (a-ox)/dx
                t3, t4 = (-b-oz)/dz, (b-oz)/dz
                lo = np.maximum(np.minimum(t1, t2), np.minimum(t3, t4))
                hi = np.minimum(np.maximum(t1, t2), np.maximum(t3, t4))
                hi = np.minimum(hi, (float(s.ground(x, z)) + h - py)/tan)
                hit["b"] |= hi > np.maximum(lo, 0)
        if "c" in parts:
            for x, y, z, R, h in s.crowns:
                ox, oy, oz = (px-x)/R, (py-y)/h, (pz-z)/R
                dx, dy, dz = sx/R, tan/h, sz/R
                A = dx*dx+dy*dy+dz*dz; B = ox*dx+oy*dy+oz*dz; C = ox*ox+oy*oy+oz*oz-1
                D = B*B-A*C
                hit["c"] |= (D > 0) & (-B + np.sqrt(np.maximum(D, 0)) > 0)
        if "t" in parts:
            for x, z, r, y0, y1 in s.trunks:
                ox, oz = px-x, pz-z
                B = ox*sx+oz*sz; D = B*B-(ox*ox+oz*oz-r*r)
                q = np.sqrt(np.maximum(D, 0)); lo, hi = np.maximum(-B-q, 0), -B+q
                hit["t"] |= (D > 0) & (hi > lo) & (py+lo*tan < y1) & (py+hi*tan > y0)
        return hit


def disk(sun, n=3, radius_deg=.265):
    """direzioni sul disco del sole: (sx,sz,tan)"""
    e, a = np.arctan(sun[2]), np.arctan2(sun[1], sun[0])
    out = []
    for i in range(n):
        for j in range(n):
            p, q = (2*(i+.5)/n-1), (2*(j+.5)/n-1)
            if p*p+q*q <= 1.01:
                ee = e + np.radians(radius_deg)*p; aa = a + np.radians(radius_deg)*q/np.cos(e)
                out.append((np.cos(aa), np.sin(aa), np.tan(ee)))
    return out
