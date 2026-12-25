# ---- Polla tra le radici (tavola concept 103) con lo specchio d'acqua. Ridefinisce forest_root_pool di cedar_flora.py senza toccarlo:
# stessa geometria e stesso seme, piu' fondo scuro e pelo dell'acqua a z = 0,30. Le facce d'acqua sono
# "M_cedar_water" (cas_slot di cedar_cascade.py): nel gioco prendono l'acqua dei fiumi (kit_library.gd).
# Va caricato dopo cedar_flora_west.py (che porta cedar_cascade.py).
POOL_Z = .30
POOL_STONE = ('#6E706C', '#62655F', '#7B7A72', '#696B6A', '#75736B')          # la pietra del torrente (gorge_rock), non un'ardesia blu
SNAG_H = 2.3                                                                  # quota media dello schianto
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
    ns["FL_STONE"] = POOL_STONE
    if C.lod == 0:
        pool_lighten(ns)
    rock = ns["fl_rock"]                                                      # corona di massi rotti e sghembi, non di scatole
    ns["fl_rock"] = lambda mb, R, pos, size, rz=0, moss=.8, cuts=5, **k: rock(mb, R, pos, size, rz=rz + R.uniform(-14, 14), moss=moss, cuts=cuts + L3(6, 4, 1), depth=(.06, .2), **k)
    bark, calls = ns["fl_bark"], []

    def snag(mb, R, p0, p1, r0, r1=None, **k):
        # il pezzo ha un fusto in due tronconi che finisce a punta: resta il primo, spezzato
        calls.append(p0)
        if len(calls) == 1:
            pool_snag(bark, mb, R, p0, r0)
    ns["fl_bark"] = snag
    ns["fl_pad"] = lambda *a, **k: None                                       # un ceppo morto non ha rami
    mb, B = ns["forest_root_pool"](R)
    for x, y, r in ((.35, 2.75, .34), (-.45, 3.2, .42), (.3, 3.5, .3)):
        ns["fl_mossball"](mb, R, (x, y, SNAG_H - .42), r, .14, .5)
    return mb, B


def pool_snag(bark, mb, R, foot, r0):
    """Ceppo di cedro schiantato: orlo a schegge, piu' alto dietro, e il legno marcio che scende al centro."""
    first, sawn = len(mb.v), hx('#7A5236')                                     # legno esposto da anni, non un taglio fresco
    bark(mb, R, foot, (foot[0] + .06, foot[1] + .08, SNAG_H), r0 * 1.12, r0 * .86, caps=(0, 1), seg=L3(8, 4, 2))
    sd = R.uniform(0, 90)
    for i in range(first, len(mb.v)):
        v = mb.v[i]
        x, y, z = v
        if z < SNAG_H - .25:
            continue
        a, t = math.atan2(y - foot[1], x - foot[0]), min(math.hypot(x - foot[0], y - foot[1]) / (r0 * .86), 1.)
        jag = .95 * max(math.sin(a + .5), 0) ** 3 + .45 * max(math.sin(a - 2.6), 0) ** 6 + .16 * n3((math.cos(a) * 3, math.sin(a) * 3, sd), 1.)
        mb.v[i] = Vector((x, y, z + jag * t ** 3 - .5 * (1 - t ** 2)))
        if mb.c[i][2] > .3:
            mb.c[i] = tuple(q * w for q, w in zip(mb.c[i], sawn))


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
    # la lama sulla soglia non e' nel pezzo: il rigagnolo (Brook) parte dal pelo della polla e scavalca la soglia
    return mb, B


FLORA["forest_root_pool"] = fl_piece(forest_root_pool_wet, POOL_SEED)
ALL["forest_root_pool"] = FLORA["forest_root_pool"]                           # stessa posizione in ALL: i semi degli altri non si muovono
