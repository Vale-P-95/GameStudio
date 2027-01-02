"""Dal personaggio vestito (accessori/monta.py unisci) al file del gioco: toglie i pezzi sempre coperti, alza tutto di 10 mm per la suola,
toglie le forme correttive che in un pezzo non spostano nulla, aggiunge le versioni per la distanza e l'ombra leggera, ritaglia le texture.

python corpo.py <vestito.glb> <wren_intero.glb approvato> <cartella texture> <uscita> [ossa.json di ossa.gd]
Scrive <uscita>/wren_intero.glb e <uscita>/texture/."""
import ctypes, json, os, sys
import numpy as np
import cv2
import meshoptimizer as mo

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "../corpo-nuovo"))
import glb
import cintura
import dettagli

# il pacchetto Python non dichiara i tipi di questa funzione: senza, un decimale non passa
from meshoptimizer.simplifier import lib

_f, _i, _n = ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint), ctypes.c_size_t
lib.meshopt_simplifyWithAttributes.argtypes = [_i, _i, _n, _f, _n, _n, _f, _n, _f, _n, ctypes.POINTER(ctypes.c_ubyte), _n, ctypes.c_float, ctypes.c_uint, _f]
lib.meshopt_simplifyWithAttributes.restype = _n

SUOLA = 0.010  # metri: la suola sta sotto il piede nudo, che nel modello era a quota zero
TESTA = glb.gira(np.array([0, 0.019, -0.015]))  # dove 16_gioco.py ha messo la testa approvata
# con la giacca si coprono le maniche della camicia e le spalle del farsetto; senza (D-138, il vestito di adesso) restano in vista e si toglie lei
GIACCA = os.environ.get("GIACCA") == "1"
COPERTI = ("wren_camicia_sotto", "wren_calzoni_laccio", "wren_giacca_laccio") + (("wren_camicia_maniche", "wren_farsetto_sotto") if GIACCA else ("wren_giacca",))
GIRO = 0.035  # metri di camicia che restano sotto il farsetto attorno al giro manica: senza, dal giro si vede il vuoto
SPOSTA = 1e-3  # una forma che in un pezzo muove meno di un millimetro non serve
# quota di triangoli da 14 metri in poi; i pezzi che mancano li' non si vedono
LONTANO = {"wren_testa": 0.10, "wren_mano": 0.10, "wren_giacca": 0.16, "wren_farsetto": 0.16, "wren_calzoni": 0.18, "wren_stivale": 0.14,
           "wren_corpo": 0.35, "wren_bracciale": 0.14, "wren_cintura": 0.16, "wren_camicia": 0.18}
OMBRA = 0.14
VOLTO = 0.36
# foglio -> (pezzi che lo usano, canali, quadrato)
FOGLI = {
    "giacca": (("wren_giacca",), ("colore", "normale", "orm", "luce"), False),
    "farsetto": (("wren_farsetto",), ("colore", "normale", "orm", "luce"), False),
    "calzoni": (("wren_calzoni",), ("colore", "normale", "orm", "luce"), False),
    "camicia": (("wren_camicia",), ("colore", "normale", "orm", "luce"), False),
    "stivali": (("wren_stivale",), ("colore", "normale", "orm", "luce"), False),
    "accessori": (("wren_bracciale", "wren_cintura", "wren_fibbie"), ("colore", "normale", "orm", "luce"), False),
    "corpo": (("wren_corpo",), ("colore", "normale", "rugosita", "mappe"), True),
}


def usa(e, i):
    """il pezzo con i soli triangoli `i` e i soli punti che servono"""
    v, k = np.unique(i, return_inverse=True)
    o = {n: x[v] for n, x in e.items() if n not in ("i", "forme", "materiale")}
    return {**o, "i": k.reshape(-1, 3), "materiale": e.get("materiale", "m"), "forme": {n: {c: x[v] for c, x in f.items()} for n, f in e["forme"].items()}}


def riduci(e, quota, errore=0.02):
    """meno triangoli sugli stessi punti: pesi, UV e forme restano quelli esatti"""
    i = e["i"].astype(np.uint32).ravel()
    p = np.ascontiguousarray(e["POSITION"], "f")
    n = np.ascontiguousarray(np.c_[e["NORMAL"], e["TEXCOORD_0"]], "f")
    d = np.zeros_like(i)
    k = mo.simplify_with_attributes(d, i, p, n, np.array([0.5, 0.5, 0.5, 0.2, 0.2], "f"), target_index_count=int(len(i) * quota) // 3 * 3, target_error=errore)
    return usa(e, d[:k].reshape(-1, 3).astype(np.int64))


def intero(e):
    """senza i triangoli ridotti a un punto (riporta.py schiaccia cosi' i pezzi tolti)"""
    x = e["POSITION"][e["i"]]
    vivo = np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1) > 1e-12
    return e if vivo.all() else usa(e, e["i"][vivo])


def giro_manica(P):
    """la camicia coperta dal farsetto torna in vista solo attorno alle maniche"""
    from scipy.spatial import cKDTree
    vista = cKDTree(np.concatenate([e["POSITION"] for n in ("wren_camicia", "wren_camicia_maniche") for e in P[n]["parti"]]))
    for e in P["wren_camicia_sotto"]["parti"]:
        vicino = vista.query(e["POSITION"])[0] < GIRO
        P["wren_camicia_maniche"]["parti"].append(usa(e, e["i"][vicino[e["i"]].all(1)]))
    unisci(P["wren_camicia_maniche"])
    # sotto il farsetto la camicia si muove come lui, cosi' non lo buca quando le spalle salgono; fuori dal giro torna se stessa
    q = P["wren_camicia_maniche"]
    e, ossa = q["parti"][0], q["ossa"]
    far = [(f, P[n]["ossa"]) for n in ("wren_farsetto", "wren_farsetto_sotto") for f in P[n]["parti"]]
    assert all(o == ossa for _, o in far)
    d, j = cKDTree(np.concatenate([f["POSITION"] for f, _ in far])).query(e["POSITION"], 6)
    k = 1 / (d + 1e-4) ** 2
    k /= k.sum(1, keepdims=True)
    w = 1 - np.clip((d[:, 0] - 0.007) / 0.020, 0, 1)
    w = (w * w * (3 - 2 * w))[:, None]

    def denso(f):
        m = np.zeros((len(f["POSITION"]), len(ossa)))
        for c in range(4):
            np.add.at(m, (np.arange(len(m)), f["JOINTS_0"][:, c].astype(int)), f["WEIGHTS_0"][:, c])
        return m
    F = np.concatenate([denso(f) for f, _ in far])
    m = w * np.einsum("vk,vkb->vb", k, F[j]) + (1 - w) * denso(e)
    e["JOINTS_0"] = np.argsort(-m, 1)[:, :4].astype(e["JOINTS_0"].dtype)
    p = np.take_along_axis(m, e["JOINTS_0"].astype(int), 1)
    e["WEIGHTS_0"] = (p / p.sum(1, keepdims=True)).astype("f")
    zero = lambda f: {c: np.zeros((len(f["POSITION"]), 3), "f") for c in ("POSITION", "NORMAL")}
    for n in dict.fromkeys(list(e["forme"]) + [n for f, _ in far for n in f["forme"]]):
        v, mia = {c: np.concatenate([f["forme"].get(n, zero(f))[c] for f, _ in far]) for c in ("POSITION", "NORMAL")}, e["forme"].get(n, zero(e))
        e["forme"][n] = {c: (w * np.einsum("vk,vkb->vb", k, v[c][j]) + (1 - w) * mia[c]).astype("f") for c in v}


def unisci(q):
    """le parti di un pezzo in una sola: stesso materiale, una chiamata di disegno"""
    L = q["parti"]
    base = np.cumsum([0] + [len(e["POSITION"]) for e in L])
    o = {k: np.concatenate([e[k] for e in L]) for k in L[0] if k not in ("i", "forme", "materiale")}
    forme = {n: {c: np.concatenate([e["forme"][n][c] if n in e["forme"] else np.zeros((len(e["POSITION"]), 3), "f") for e in L]) for c in ("POSITION", "NORMAL")}
             for n in dict.fromkeys(n for e in L for n in e["forme"])}
    q["parti"] = [{**o, "i": np.concatenate([e["i"] + b for e, b in zip(L, base)]), "materiale": L[0].get("materiale", "m"), "forme": forme}]


def snellisci(e):
    e["forme"] = {n: f for n, f in e["forme"].items() if not n.startswith("cor_") or np.linalg.norm(f["POSITION"], axis=1).max() > SPOSTA}
    for f in e["forme"].values():
        fermi = np.linalg.norm(f["POSITION"], axis=1) < 2e-5
        for x in f.values():
            x[fermi & (np.linalg.norm(x, axis=1) < 0.01)] = 0
    return e


def isole(t, n):
    """una etichetta per punto: i pezzi staccati della mappa"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    a = np.r_[t[:, 0], t[:, 1]]
    b = np.r_[t[:, 1], t[:, 2]]
    return connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)))[1]


def ritaglia(nome, pezzi, canali, quadrato, da, a):
    """tiene del foglio solo i rettangoli che si vedono ancora, alla stessa risoluzione; restituisce quanto e' piu' piccolo"""
    im = {c: cv2.imread(f"{da}/{nome}_{c}.png", cv2.IMREAD_UNCHANGED) for c in canali}
    lato = max(x.shape[0] for x in im.values())
    passo = 64 * lato // 2048  # celle: cosi' ogni canale, anche ridotto, cade su un pixel intero e su un blocco BC7
    L = []
    for e in pezzi:
        uv = e["TEXCOORD_0"]
        g = isole(e["i"], len(uv))
        for k in range(g.max() + 1):
            m = np.where(g == k)[0]
            lo = np.floor((uv[m].min(0) * lato - 10) / passo).clip(0).astype(int)
            hi = np.ceil((uv[m].max(0) * lato + 10) / passo).astype(int).clip(1, lato // passo)
            L.append([lo, hi, [(e, m)]])
    unito = True
    while unito:  # rettangoli che si toccano diventano uno
        unito = False
        for x in range(len(L)):
            for y in range(len(L) - 1, x, -1):
                if (L[x][0] < L[y][1]).all() and (L[y][0] < L[x][1]).all():
                    L[x] = [np.minimum(L[x][0], L[y][0]), np.maximum(L[x][1], L[y][1]), L[x][2] + L[y][2]]
                    del L[y]
                    unito = True
    L.sort(key=lambda r: -(r[1] - r[0])[1])
    celle = lato // passo
    meglio = None
    for w in range(celle // 8, celle + 1, celle // 8):
        for h in range(celle // 8, celle + 1, celle // 8):
            if quadrato and w != h or meglio and w * h >= meglio[0]:
                continue
            pieno = np.zeros((h, w), bool)
            dove = []
            for lo, hi, _ in L:
                s = hi - lo
                posto = next(((x, y) for y in range(h - s[1] + 1) for x in range(w - s[0] + 1) if not pieno[y:y + s[1], x:x + s[0]].any()), None)
                if posto is None:
                    break
                pieno[posto[1]:posto[1] + s[1], posto[0]:posto[0] + s[0]] = True
                dove.append(posto)
            else:
                meglio = (w * h, w, h, dove)
    _, w, h, dove = meglio
    if w * h > 0.8 * celle * celle:  # non vale la pena
        w = h = celle
        dove = [tuple(r[0]) for r in L]
    for c, x in im.items():
        p = passo * x.shape[0] // lato
        y = np.zeros((h * p, w * p) + x.shape[2:], x.dtype)
        y[:] = np.median(x[::16, ::16].reshape((-1,) + x.shape[2:]), 0)
        for (lo, hi, _), q in zip(L, dove):
            s = hi - lo
            y[q[1] * p:(q[1] + s[1]) * p, q[0] * p:(q[0] + s[0]) * p] = x[lo[1] * p:hi[1] * p, lo[0] * p:hi[0] * p]
        if c == "luce":
            y = y if y.ndim == 2 else y[..., 2]
        cv2.imwrite(f"{a}/{nome}_{c}.png", y)
    for (lo, _, chi), q in zip(L, dove):
        for e, m in chi:
            e["TEXCOORD_0"][m] = (e["TEXCOORD_0"][m] * celle + (np.array(q) - lo)) / [w, h]
    print(f"{nome}: foglio {w * passo}x{h * passo} invece di {lato}")
    return w / celle


def main():
    vestito, approvato, tex, uscita = sys.argv[1:5]
    os.makedirs(uscita + "/texture", exist_ok=True)
    j, _ = glb.apri(vestito)
    nodi = j["nodes"]
    padre = {c: i for i, n in enumerate(nodi) for c in n.get("children", [])}
    giunti = j["skins"][0]["joints"]
    riposo = json.load(open("gioco/ossa_riposo.json"))
    ossa = []
    for i in giunti:
        m = np.array(riposo[nodi[i]["name"]])
        m[1, 3] += SUOLA if nodi[i]["name"] != "root" else 0
        ossa.append((nodi[i]["name"], nodi[padre[i]]["name"] if padre.get(i) in giunti else None, m))
    nomi = [o[0] for o in ossa]
    tutti = glb.pezzi(vestito)
    dettagli.fogli(tex, uscita + "/fogli")
    tex = uscita + "/fogli"
    for n in ("wren_stivale_sx", "wren_stivale_dx"):
        tutti[n]["parti"] = [dettagli.suola(e) for e in tutti[n]["parti"]]
    dettagli.fibbia(tutti)
    if len(sys.argv) > 5:
        cintura.sistema(tutti, sys.argv[5])
    if not GIACCA:
        giro_manica(tutti)
    P = {n: [snellisci(intero(e)) for e in q["parti"]] for n, q in tutti.items() if n not in COPERTI}
    for n, parti in P.items():
        for e in parti:
            e["materiale"] = "stoffa" if "TEXCOORD_1" in e else "pelle" if n.startswith(("wren_corpo", "wren_mano", "wren_testa")) else "m"
            e["POSITION"] = e["POSITION"] + np.array([0, SUOLA, 0], "f")
    for nome, (chi, canali, quadrato) in FOGLI.items():
        if not any(n.startswith(chi) for n in P):
            continue
        k = ritaglia(nome, [e for n, parti in P.items() if n.startswith(chi) for e in parti], canali, quadrato, tex, uscita + "/texture")
        if nome == "corpo":
            print("scala dei pori del corpo", round(110 * k, 2))
    # da lontano: capelli, occhi e bocca gia' approvati; il resto si riduce sugli stessi punti
    for n, q in glb.pezzi(approvato).items():
        if n[-3:] not in ("_l1", "_l2") or not n.startswith("wren_") or n.startswith(("wren_testa", "wren_collo", "wren_mano")):
            continue
        k = np.array([nomi.index(a) if a in nomi else 0 for a in q["ossa"]])
        for e in q["parti"]:
            e["POSITION"] = (e["POSITION"] + TESTA + [0, SUOLA, 0]).astype("f")
            e["JOINTS_0"] = k[e["JOINTS_0"].astype(int)]
        P[n] = q["parti"]
    P["wren_testa_l1"] = [riduci(e, VOLTO, 0.005) for e in P["wren_testa"]]
    for n in [n for n in P if n[-3:] not in ("_l1", "_l2")]:
        quota = next((v for k, v in LONTANO.items() if n.startswith(k)), None)
        if quota:
            P[n + "_l2"] = [riduci({**e, "forme": {}}, quota) for e in P[n]]
    # un pezzo solo, 2 mm dentro la superficie vera
    om = [riduci({k: e[k] for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0", "i")} | {"forme": {}}, OMBRA)
          for n, q in P.items() if n.startswith(tuple(LONTANO)) and n[-3:] not in ("_l1", "_l2") for e in q]
    om += [{k: e[k] for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0", "i")} for e in P["wren_capelli_l2"]]
    base = np.cumsum([0] + [len(e["POSITION"]) for e in om])
    o = {k: np.concatenate([e[k] for e in om]) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0")}
    o["POSITION"] = o["POSITION"] - o["NORMAL"] * 0.002
    P["OmbraWren"] = [{**o, "i": np.concatenate([e["i"] + b for e, b in zip(om, base)]), "forme": {}, "materiale": "m"}]
    W = glb.Scrivi()
    W.scheletro(ossa)
    conto = {}
    for n, parti in P.items():
        W.pezzo(n, parti)
        c = conto.setdefault(n[-3:] if n[-3:] in ("_l1", "_l2") else "ombra" if n == "OmbraWren" else "l0", [0, 0, 0])
        for e in parti:
            c[0] += len(e["i"])
            c[1] += len(e["POSITION"])
            c[2] += len(e["POSITION"]) * len(e["forme"])
    W.salva(uscita + "/wren_intero.glb")
    for k, c in conto.items():
        print(k, "triangoli", c[0], "punti", c[1], "punti x forme", c[2])
    print("MB", round(os.path.getsize(uscita + "/wren_intero.glb") / 1e6, 1))


main()
