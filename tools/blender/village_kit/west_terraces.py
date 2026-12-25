# ---------- Scrivenhold ovest: cio' che lega le quattro terrazze del distretto degli archivi (tavola 6 dell'estensione).
# Gradinate strette fra una terrazza e l'altra e il muro senza balaustra dove sbarca il montacarichi dei libri.
# Stessa pietra e stesse spallette della scalea del viale (avenue.py), larghezza da vicolo.
WT_RISE, WT_TREAD = .16, .36                                                                # alzata e pedata della scalea del viale

def wt_steps(H, hw=2.):
    def go(R):
        """Gradinata larga 4 m che sale H verso +Y: spallette con copertina, un pilastrino in basso e uno in alto. Origine al piede, al centro."""
        mb = MB(); n = round(H/WT_RISE); L = n*WT_TREAD; k = L3(3, 3, 2)
        for i in range(n):
            cut = [-hw]+[lerp(-hw, hw, (j+R.uniform(-.22, .22))/k) for j in range(1, k)]+[hw]
            for a, b in zip(cut, cut[1:]):
                with tint(mb, R.choice(AST)): cut_box(mb, a+.004, b-.004, L*i/n-.03, L*(i+1)/n+.02, H*(i+1)/n+R.uniform(-.004, .004), H/n+.02, R.uniform(.88, 1.05), .028)
        ang = math.degrees(math.atan2(H, L)); at = lambda z: max(-.4, min(L, (z-.12)*L/H))
        for sg in (-1, 1):
            for x, rz in ((sg*(hw+.5), 90*sg), (sg*hw, -90*sg)):
                with put(mb, x, 0, 0, rz):
                    s_ = 1 if rz > 0 else -1
                    cut_wall(mb, R, (lambda p, q: [(at(q), L)]) if rz > 0 else (lambda p, q: [(-L, -at(q))]), -.3, H+.12, .03, .40)
                    P_ = [(-.05*s_, .012, -.3), (L*s_, .012, -.3), (L*s_, .012, H+.30), (-.05*s_, .012, .28)]; quad(mb, P_ if s_ > 0 else P_[::-1], PLASTER, .72)
            with put(mb, sg*(hw+.25), 0, .26, 90, 0, -ang), tint(mb, HS3): coping(mb, R, -.05, math.hypot(L, H)+.05, .33, 0, .9, .14)
            for y, z in ((-.25, 0), (L+.05, H)):
                with put(mb, sg*(hw+.25), y, z), tint(mb, HS3): worn_slab(mb, R, -.34, .34, -.34, .34, .85, 1.1); worn_slab(mb, R, -.42, .42, -.42, .42, 1.0, .16)
        with put(mb, -(hw+.25), -.25, 0): planter(mb, R, 0, 0, 1.0, .28, .34, 80)
        tufts_at(mb, R, -hw, hw, -.15, -.05, 0, L3(5, 3, 1))
        return mb, [((-hw, 0, -.3), (hw, L, 0), 0., H)]+[((min(sg*hw, sg*(hw+.5)), -.6, -.3), (max(sg*hw, sg*(hw+.5)), L+.4, 0), .9, H+.9) for sg in (-1, 1)]
    return go

def wt_sill(R):
    """Muro alto 4,8 m, modulo di 3,5 m, senza balaustra: la soglia in cima e' lo sbarco del montacarichi. Fronte a y = 0 verso -Y."""
    mb = MB(); H, X = 4.8, 1.75
    with put(mb, -X, 0, 0):
        cut_wall(mb, R, lambda p, q: [(0, 2*X)], -.3, .55, .14, .42, (.8, 1.3), .035); cut_wall(mb, R, lambda p, q: [(0, 2*X)], .55, H-.16, .05, .40, (.7, 1.2))
        cornice(mb, 0, 2*X, .55, ((.10, .19),))
        k = L3(4, 4, 2)
        for i in range(k):
            with tint(mb, HS3): cut_box(mb, lerp(0, 2*X, i/k)+.005, lerp(0, 2*X, (i+1)/k)-.005, -.06, .62, H, .16, R.uniform(.92, 1.06), .03)
    return mb, [((-X, -.12, -.3), (X, .4, H))]

WEST_TERRACES = {"hold_arch_steps_160": wt_steps(1.6), "hold_arch_steps_320": wt_steps(3.2), "hold_arch_sill_480": wt_sill}
