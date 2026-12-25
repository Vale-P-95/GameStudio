# ---- Polla tra le radici (tavola concept 103) con lo specchio d'acqua. Ridefinisce forest_root_pool di cedar_flora.py senza toccarlo:
# stessa geometria e stesso seme, piu' fondo scuro, pelo dell'acqua a z = 0,30 e scolo sulla soglia. Le facce d'acqua sono
# "M_cedar_water" (cas_slot di cedar_cascade.py): nel gioco prendono l'acqua dei fiumi (kit_library.gd).
# Va caricato dopo cedar_flora_west.py (che porta cedar_cascade.py).
POOL_Z = .30
POOL_SEED = 7300 + 15 * 23                                                    # il seme che il pezzo ha in FLORA


def pool_as_lod(lod, f, mb, *a, **k):
    """Chiama un aiutante del kit con il dettaglio di un altro LOD."""
    g = globals()
    old = g["C"]
    g["C"] = LodCfg(lod)
    try:
        return f(mb, *a, **k)
    finally:
        g["C"] = old


def pool_lighten(ns):
    """LOD0 sotto i 12000 triangoli: ciottoli del fondo (sott'acqua) al dettaglio del LOD2, radici, felci e muschio piu' magri."""
    cob, root, ball, ferns, rock = ns["fl_cob"], ns["great_root"], ns["fl_mossball"], ns["st_ferns"], ns["fl_rock"]
    ns["fl_cob"] = lambda mb, R, p, s, *a, **k: pool_as_lod(2 if p[2] < 0 else 1, cob, mb, R, p, s, *a, **k)
    ns["great_root"] = lambda mb, path, rad, n, m, *a, **k: root(mb, path, rad, 8, 16, *a, **k)
    ns["fl_mossball"] = lambda mb, R, p, r, h, fuzz=1.: ball(mb, R, p, r, h, fuzz * .55)
    ns["st_ferns"] = lambda mb, R, pts: pool_as_lod(1, ferns, mb, R, pts)
    ns["fl_rock"] = lambda mb, R, pos, size, *a, **k: pool_as_lod(1, rock, mb, R, pos, size, *a, **k) if size[2] < .4 else rock(mb, R, pos, size, *a, **k)


def pool_dry(R):
    """La polla asciutta di cedar_flora.py, con i suoi aiutanti: floe_tools.py ridefinisce fl_tuft e altri nomi fl_*, qui si rileggono gli originali."""
    ns = dict(globals())                                                      # copia di adesso: C (il LOD) e' quello giusto
    exec(compile(open(f"{HERE}/cedar_flora.py").read(), "cedar_flora.py", "exec"), ns)
    if C.lod == 0:
        pool_lighten(ns)
    return ns["forest_root_pool"](R)


def pool_pt(r, a, z):
    """Stessa ellisse del pezzo: angolo in gradi, y schiacciata a 0,86."""
    return Vector((math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r * .86, z))


def pool_disc(mb, rings, n, mat, col):
    """Ellisse ad anelli concentrici [(raggio, quota)], facce in su; col(k) = tinta dell'anello."""
    vs = [Vector((0, 0, rings[0][1]))]
    cs = [col(0)]
    for k, (r, z) in enumerate(rings[1:], 1):
        for i in range(n):
            vs.append(pool_pt(r, 360 * i / n, z))
            cs.append(col(k))
    fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(len(rings) - 2):
        a, b = 1 + k * n, 1 + (k + 1) * n
        fs += [(a + i, b + i, b + (i + 1) % n, a + (i + 1) % n) for i in range(n)]
    old = getattr(mb, 't', None)
    mb.t = None
    mb.add(vs, fs, [uv(PLASTER, .5 + v.x / 6, .5 + v.y / 6) for v in vs], cs, mat=mat, smooth=False)
    mb.t = old


def forest_root_pool_wet(R):
    """Polla cinta da grandi radici, piena: diametro interno 4 m, scolo a destra davanti. Pelo dell'acqua a z = 0,30."""
    mb, B = pool_dry(R)
    n = L3(32, 20, 12)
    # fondo: ardesia verde-azzurra, piu' scura al centro (sotto i ciottoli alti, sopra il terreno)
    bed = [hx(c) for c in ('#1E4A50', '#24545A', '#3A645C', '#5A6A58')]
    pool_disc(mb, ((0, .012), (.8, .012), (1.5, .010), (2.35, .008)), n, 0, lambda k: bed[k])
    # pelo dell'acqua: l'orlo finisce sotto le pietre della corona
    pool_disc(mb, ((0, POOL_Z), (1.3, POOL_Z), (2.42, POOL_Z)), n, cas_slot(), lambda k: (1., 1., 1.))
    # scolo: lama sulla soglia, salto e rigagnolo ai piedi (angolo 308, fra le pietre aperte della corona)
    out = pool_pt(1., 308, 0).normalized()
    side = Vector((-out.y, out.x, 0))
    path = ((2.25, POOL_Z + .002, .36), (2.62, .285, .33), (2.82, .25, .34), (2.95, .12, .38), (3.08, .045, .46), (3.45, .03, .42), (3.8, .015, .22))
    left, right = [], []
    for r, z, w in path:
        c = pool_pt(r, 308, z)
        left.append(c - side * w)
        right.append(c + side * w)
    n_ = len(left)
    vs = [v for pair in zip(left, right) for v in pair]
    fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n_ - 1)]
    old = getattr(mb, 't', None)
    mb.t = None
    mb.add(vs, fs, [uv(PLASTER, .5 + v.x / 6, .5 + v.y / 6) for v in vs], [(1., 1., 1.)] * len(vs), mat=cas_slot(), smooth=False)
    mb.t = old
    return mb, B


FLORA["forest_root_pool"] = fl_piece(forest_root_pool_wet, POOL_SEED)
ALL["forest_root_pool"] = FLORA["forest_root_pool"]                           # stessa posizione in ALL: i semi degli altri non si muovono
