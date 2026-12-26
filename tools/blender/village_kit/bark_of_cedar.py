# ---- Cedar Deep: i pezzi del kit da cui esce legno vivo portano la corteccia degli alberi del bosco.
# La polla sta ai piedi di un cedro gigante: le sue radici sono dello stesso albero (cedar_pool.py le raccoglie).
BARK_OF["forest_root_pool"] = "cedar_giant"
CD_SIDES = (10, 8, 5)                                                         # lati di una radice per livello di dettaglio


def cd_add(mb, v, lod):
    """Come bark_add, ma nessuna membra e' un fusto: niente piede che scende sotto terra ne' rilievo inciso, il pezzo resta attorno ai 12000 triangoli."""
    import numpy as np
    mt, br, _ = _tree_tools()
    out = mt.Mesh(br.Bark(mt.BARKS, BARK_OF[v]), False)
    for b in LIMBS_:
        p, r = np.array(b["p"], float), np.array(b["r"], float)
        e = p[-1] - p[-2]
        p = np.vstack([p, p[-1] + e / np.linalg.norm(e) * r[-1] * .7])        # punta tonda, mai un tubo aperto
        mt.tube(out, {"p": p, "r": np.r_[r, .004], "twist": 0.}, CD_SIDES[lod], (1, 1, 2)[lod], 2., None, times=2 if lod == 0 else 1)
    k = len(mb.v)
    mb.v += [Vector([float(z) for z in p]) for p in out.v]
    mb.c += [(0., float(c[1]), float(c[2])) for c in out.c]                   # rosso 0: niente vento
    for f in out.f:
        mb.f.append([k + i for i in f])
        mb.uv.append([tuple(float(z) for z in out.uv[i]) for i in f])
        mb.m.append(BARK_SLOT[BARK_OF[v]])
        mb.sm.append(True)
    return k, out.n


def cd_hook():
    """bark_add nasce dopo questo file: si avvolge alla prima radice raccolta."""
    global bark_add
    if getattr(bark_add, "cedar", False):
        return
    plain = bark_add
    def bark_add(mb, v, lod):
        return cd_add(mb, v, lod) if v == "forest_root_pool" else plain(mb, v, lod)
    bark_add.cedar = True
