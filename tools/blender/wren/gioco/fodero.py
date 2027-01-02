"""Chiude la mano sinistra di Wren attorno al fodero, da fuori e sotto la bocca, sulla pelle e sul fodero veri del gioco.

python fodero.py presa <cartella definitivo>      (circa 30 s) scrive "fodero" in wren_impugnatura.json
python fodero.py clip <cartella definitivo>       (circa 20 s) riscrive il braccio sinistro di Estrae e Rinfodera attorno a quella presa
python fodero.py misura <cartella definitivo> <pose.json>      quanto la pelle entra nel fodero nel gioco, in ogni fotogramma

Il fodero e' piatto: il palmo sta sulla faccia esterna, le dita girano attorno al bordo davanti e si chiudono su quella interna, il pollice si
appoggia sulla faccia esterna, sotto la bocca. Dita e limiti sono quelli di impugna.py. Niente puo' entrare nel fodero, che qui e' pieno: cosi' la
lama che ci scorre dentro non attraversa mai la mano."""
import json, os, sys
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull, cKDTree
from scipy.spatial.transform import Rotation as Ro

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import impugna, mosse, polsi, presa
from impugna import ALTO, BASSO, DITA, RAGGIO, SCALA, glb, inv

BOCCA = .024  # fin qui c'e' la ghiera della bocca: le dita stanno sotto (m, lungo il fodero)
BANDA = np.r_[.030, .035, .025, np.radians([40, 28, 14])]


class Fodero:
    """distanza con segno dal fodero, pieno anche dentro; x verso il bordo davanti, y verso la punta, z verso fuori"""
    def __init__(s, cartella, passo=.0015):
        import trimesh
        e = glb.pezzi(f"{cartella}/spada/wpn_wren_scabbard.glb")["WrenScabbard"]["parti"][0]
        m = trimesh.Trimesh(e["POSITION"], e["i"], process=False)
        x, _ = trimesh.sample.sample_surface(m, 400000, seed=1)
        x = x[x[:, 1] < .25]
        s.a, s.passo = np.array([-.1, -.05, -.06]), passo
        n = np.ceil(np.array([.19, .27, .12]) / passo).astype(int)
        assi = [s.a[i] + np.arange(n[i]) * passo for i in range(3)]
        g = np.stack(np.meshgrid(*assi, indexing="ij"), -1)
        D = cKDTree(x).query(g.reshape(-1, 3), workers=-1)[0].reshape(n)
        for k, y in enumerate(assi[1]):  # il corpo del fodero, fetta per fetta, senza gli anelli dietro
            f = x[(abs(x[:, 1] - y) < .003) & (x[:, 0] > -.0445)][:, [0, 2]]
            if len(f) < 20 or y < x[:, 1].min():
                continue
            h = ConvexHull(f).equations
            dentro = (np.einsum("ij,abj->abi", h[:, :2], g[:, k][..., [0, 2]]) + h[:, 2] < 0).all(-1)
            D[:, k][dentro] *= -1
        s.D = D

    def __call__(s, X):
        return map_coordinates(s.D, ((X - s.a) / s.passo).T, order=1, mode="nearest")


class Mano(impugna.Pugno):
    def costo(s, x, base, t0):
        S, M = s.spada(base, x[:6]), s.catene(s.dita(x[6:]))
        X = s.pelle(M, s.pochi)
        L = (np.c_[X, np.ones(len(X))] @ inv(S).T)[:, :3]
        D = s.distanza(L) * SCALA
        vicini = lambda o, n=max(2, 16 // (320 // s.quanti)): np.sort(D[s.zone[o + s.lato]])[:n].mean()
        e = [np.minimum(D + s.cede, 0) * 300 * s.fitto]
        e.append([(np.maximum(np.sort(D[s.palmo[s.pochi]])[:s.quanti], -.001).mean() + .0005) * 700])
        e.append([max(vicini(f"DEF-{d}.0{i}") + .0003, 0) * (80, 250, 450)[i - 1] for d in DITA[1:] for i in (1, 2, 3)])
        e.append([max(vicini("DEF-thumb.03") + .0003, 0) * 300, max(vicini("DEF-thumb.02"), 0) * 60])
        e.append(np.minimum(L[:, 1] - np.where(s.del_pollice, .002, BOCCA), 0) * s.davanti * 120)  # sotto la bocca
        C = {d: s.capsule(M, d) for d in DITA}
        tra = lambda a, b: np.linalg.norm(a[:, None] - b[None], axis=-1)
        for a, b in zip(DITA[1:], DITA[2:]):
            e.append([min(tra(C[a][i], C[b][k])[1:, 1:].min() - (RAGGIO[a] + RAGGIO[b]) * .9, 0) * 400 for i in range(3) for k in range(3)])
        e.append([min(tra(C["thumb"][i], C[d][k]).min() - (RAGGIO["thumb"] + RAGGIO[d]) * .95, 0) * 500 for d in DITA[1:3] for k in range(3) for i in (1, 2)])
        r = s.stira(M)
        e += [np.maximum(r - 1.3, 0) * 1.2, np.maximum(.55 - r, 0) * .8]
        V = x[12:].reshape(4, 4)
        e += [V[:, 0], (V[:, 3] - .5 * V[:, 2]) * .8, np.diff(V[:, 1]) * 2, np.diff(V[:, 2]) * .8, x[6:12] * [.3, .5, 1.5, .25, 1.5, .25], (x[3:6] - t0[3:6]) * 1.5]
        return np.concatenate([np.ravel(a) for a in e])

    def distanza(s, L):
        """palmo e pollice stanno solo sulla faccia di fuori, le ultime due falangi solo su quella interna: chi passa dall'altra parte e' dentro"""
        spesso = np.where(L[:, 1] < BOCCA - .002, .0122, .0085)
        bordo = np.maximum(abs(L[:, 0]) - .0445, -.0133 - L[:, 1])
        oltre = np.maximum(bordo, np.where(s.da_fuori, L[:, 2], -L[:, 2]) - spesso)
        return np.where((s.da_fuori | s.da_dentro) & (oltre < 0), oltre, s.campo(L))

    def scelti(s, uno_su):
        s.pochi, s.quanti = s.mano[::uno_su], 160 // uno_su
        P = s.P[s.pochi]
        s.cede = .0006 + .0014 * (P[:, 0] > .5) + .0010 * (P[:, 1] > .4)
        s.del_pollice = P[:, 1:4].sum(1) > .05
        s.da_fuori = P[:, 0] + P[:, 1:4].sum(1) > .5
        s.da_dentro = P[:, [6, 9, 12, 15]].sum(1) > .5
        s.davanti = (s.X0[s.pochi, 1] > .03) * 1.0
        s.zone = {o: np.where(P[:, 1 + i] > .6)[0] for i, o in enumerate(s.ossa)}
        s.fitto = (uno_su / 2) ** .5

    def cerca(s, base, t0):
        s.scelti(6)
        lo, hi = np.r_[t0 - BANDA, BASSO], np.r_[t0 + BANDA, ALTO]
        opz = dict(bounds=(lo, hi), x_scale=np.r_[[.01] * 3, np.ones(25)], args=(base, t0))
        prove = []
        for y in (0, 20):
            for p in ([20, 0, 0, 10, 0, 5], [15, -30, 0, 10, 0, 5]):
                x = np.clip(np.r_[t0 + np.radians([0, 0, 0, y, 10, 0]), np.radians(p + [0, 65, 60, 40] * 4)], lo + 1e-5, hi - 1e-5)
                prove.append(least_squares(s.costo, x, max_nfev=30, **opz))
        s.scelti(2)
        return least_squares(s.costo, min(prove, key=lambda r: r.cost).x, max_nfev=12, **opz)


def base(giro=0.0):
    """il fodero contro il palmo della sinistra: bordo davanti verso le dita, punta verso il mignolo, faccia esterna verso il palmo"""
    B = np.eye(4)
    B[:3, :3] = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.0]]).T @ Ro.from_euler("z", giro, degrees=True).as_matrix() * SCALA
    B[:3, 3] = np.array([-.030, .062, .01]) - B[:3, 1] * .078
    return B


def scrivi_presa(cartella, giro):
    p = Mano(cartella, ".L", Fodero(cartella))
    B = base(giro)
    r = p.cerca(B, np.zeros(6))
    S, M = p.spada(B, r.x[:6]), p.catene(p.dita(r.x[6:]))
    X = p.pelle(M, p.mano)
    L = (np.c_[X, np.ones(len(X))] @ inv(S).T)[:, :3]
    p.scelti(1)
    D, t, g = p.distanza(L) * SCALA * 1000, p.stira(M), np.degrees(r.x[6:]).round().astype(int)
    print(f"presa: costo {r.cost:.1f}, {(abs(D) < 1.5).sum()} punti a contatto, {(abs(D[p.palmo[p.mano]]) < 2).sum()} del palmo; pelle dentro al massimo {-D.min():.1f} mm,"
          f" {(D < -2).sum()} punti oltre 2; dita ad almeno {L[~p.del_pollice & (p.davanti > 0), 1].min() * 1000:.0f} mm dalla bocca; pelle tirata al massimo {t.max():.2f}\n"
          f"   spostata {np.round(r.x[:3] * 1000).tolist()} mm {np.degrees(r.x[3:6]).round().tolist()} gradi; pollice {g[:6].tolist()} dita {g[6:].reshape(4, 4).tolist()}")
    file = cartella + "/wren_impugnatura.json"
    d = json.load(open(file))
    aperta = r.x[6:].copy()
    aperta[:2] += np.radians([12, 0])
    for i in range(4):
        aperta[7 + 4 * i:10 + 4 * i] = np.radians([0, 20, 10])
    d["fodero"] = dict(aperta={n: np.round(v.as_quat(), 6).tolist() for n, v in p.dita(np.clip(aperta, BASSO, ALTO)).items()}, fodero=np.round(S, 6).tolist(), dita={n: np.round(v.as_quat(), 6).tolist() for n, v in p.dita(r.x[6:]).items()})
    json.dump(d, open(file, "w"))


def accosta(p, H, F, tiene, dita, libere, posa):
    """la mano va sul fodero: p da 0 (libera) a 1 (chiusa). Arriva da fuori con le dita distese, appoggia il palmo, poi chiude le dita attorno al bordo:
    cosi' niente attraversa il fodero, e al contrario nemmeno quando lo lascia.
    H: mano libera, F: fodero, tiene: mano nel fodero, dita: presa di wren_impugnatura.json, libere: dita libere (pose locali), posa: dove scriverle"""
    M = polsi.fra(H, F @ tiene, sfuma(p, 0, .72))
    M[:, :3, 3] += F[:, :3, 2] * (ARIA * sfuma(p, 0, .3) * (1 - sfuma(p, .45, .78)))[:, None]
    for n in dita["dita"]:
        v = [Ro.from_quat(dita[k][n]) for k in ("aperta", "dita")]
        a = Ro.from_matrix(libere[n][:, :3, :3])
        for b, w in ((v[0], sfuma(p, .05, .45)), (v[1], sfuma(p, .74, 1))):
            a = a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])
        posa[n] = np.repeat(libere[n][:1], len(p), 0)
        posa[n][:, :3, :3] = a.as_matrix()
    return M


ARIA = .035  # quanto la mano passa al largo della faccia esterna prima di appoggiarsi (m)
# mossa: fotogrammi in cui la mano arriva sul fodero e in cui lo lascia; estraendo arriva in `Calma`, che lo tiene, e rinfoderando parte da li'
TIENE = {"Estrae": ((0, 17), None), "Rinfodera": (None, (82, 106))}


def sfuma(f, a, b):
    x = np.clip((f - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def scrivi_clip(cartella):
    O, pr = mosse.Ossa(cartella + "/wren_intero.glb"), json.load(open(cartella + "/wren_impugnatura.json"))["fodero"]
    zone = json.load(open(cartella + "/wren_correttive.json"))["zones"]
    cerniera = next(z for z in zone if z["zone"] == "gomito")["axis"]
    tiene = np.diag([SCALA] * 3 + [1]) @ inv(np.array(pr["fodero"]))
    dati = json.load(open(cartella + "/wren_spada.json"))
    file = cartella + "/wren_spada.glb"
    j, d = glb.apri(file)
    d = bytearray(d)
    for q in j["animations"]:
        arriva, lascia = TIENE[q["name"]]
        _, L = mosse.leggi(j, bytes(d), q, O)
        G, v = O.mondo(L), np.array(dati[q["name"]]["fodero"])
        F = np.repeat(np.eye(4)[None], len(v), 0)
        F[:, :3, :3], F[:, :3, 3] = Ro.from_quat(v[:, :4]).as_matrix(), v[:, 4:7]
        F = G["DEF-hips"] @ inv(O.glo["DEF-hips"]) @ F
        f = np.arange(len(v))
        p = np.clip((f - arriva[0]) / (arriva[1] - arriva[0]) if arriva else (lascia[1] - f) / (lascia[1] - lascia[0]), 0, 1)
        libere = {n: np.repeat(L[n][-1 if lascia else 0][None], len(f), 0) for n in pr["dita"]}
        b = polsi.Braccio(O, G, ".L", cerniera)
        H = accosta(p, G[b.h], F, tiene, pr, libere, L)
        r, _ = polsi.sistema(b, lambda a: H, len(f), np.zeros(1), lambda a: a[:, None] * 0)
        polsi.misura(q["name"] + " sinistra", r)
        polsi.metti(O, G, L, {".L": (b, r, H)})
        polsi.riscrivi(j, d, q, L, ".L")
    t = open(file, "rb").read()
    open(file, "wb").write(t[:len(t) - len(d)] + bytes(d))


def misura(cartella, file):
    """nel gioco, fotogramma per fotogramma (pose scritte da tools/godot/wren_stance.gd): quanto la pelle della mano entra nel fodero"""
    p = Mano(cartella, ".L", Fodero(cartella))
    p.scelti(3)
    p.pochi = p.mano[::3]
    D = json.load(open(file))

    def q(v):
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = Ro.from_quat(v[3:]).as_matrix(), v[:3]
        return M
    prima, righe = None, []
    for t, d in enumerate(D):
        h = inv(q(d["DEF-hand.L"]))
        X = p.pelle(np.stack([h @ q(d[o]) for o in p.ossa]), p.pochi)
        S = h @ q(d["sheath"]) @ np.diag([SCALA] * 3 + [1])
        m = -p.campo((np.c_[X, np.ones(len(X))] @ inv(S).T)[:, :3]) * SCALA * 1000
        righe.append((t, d["clip"] + "+" + d["move"], m.max(), (m > 4).sum()))
    for n in dict.fromkeys(r[1] for r in righe):
        s = [r for r in righe if r[1] == n]
        x = max(s, key=lambda r: r[2])
        print(f"  {n:26s} {s[0][0]:4d}-{s[-1][0]:4d}  dentro al massimo {max(x[2], 0):4.1f} mm al fotogramma {x[0]}, {max(r[3] for r in s)} punti oltre 4 mm; oltre 4 mm in {sum(r[2] > 4 for r in s)} fotogrammi: {[r[0] for r in s if r[2] > 4][:40]}")


if __name__ == "__main__":
    if sys.argv[1] == "presa":
        scrivi_presa(sys.argv[2], 0)
    elif sys.argv[1] == "clip":
        scrivi_clip(sys.argv[2])
    else:
        misura(*sys.argv[2:4])
