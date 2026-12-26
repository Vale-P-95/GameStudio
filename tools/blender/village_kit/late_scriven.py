# ---------- Scrivenhold, tavola 07 (viale): galleria coperta lunga, palazzi con un piano in piu' e orologio della torre della Cancelleria.
_sv_src = open(f"{HERE}/avenue.py").read()
_sv_src = _sv_src[_sv_src.index("def palazzo(kind):"):_sv_src.index("def sky_gallery(R):")]
exec(compile(_sv_src.replace("def palazzo(kind):", "def sv_high_palazzo(kind):").replace("range(3)", "range(len(F)-1)").replace("R.random() < .72", "R.random() < .92").replace(".get(kind, AFL)", ".get(kind, (3.7, 6.9, 10.0, 13.1, 16.1))").replace("(4.4, 8.0, 11.5, 14.9)", "(4.4, 7.9, 11.3, 14.6, 17.6)"), "sv_high_palazzo", "exec"), globals())


def sv_long_gallery(R):
    """Galleria coperta del viale: mezzo arco di conci che esce dal muro verso -Y per 13,6 m, corridoio con sei finestre e loggia aperta in punta.
    Origine a terra sulla linea del muro; imposta dell'arco a 5 m, piano a 13 m (il quarto piano dei palazzi alti), colmo a 17,9 m."""
    mb = MB(); hw, L, F, H = 1.9, 13.6, 13.0, 15.75; Lc = 10.6; z0 = 5.0; und = lambda t: lerp(z0, F-1.0, math.sin(min(t, 1)*math.pi/2)**.62)
    n = L3(22, 14, 8)
    m = L3(30, 15, 8)
    with put(mb, 0, 0, 0, -90), tint(mb, '#5E6674'):                                                     # intradosso a file di conci, da spalla a spalla
        for k in range(m):
            a, b = Vector((L*k/m, 0, und(k/m))), Vector((L*(k+1)/m, 0, und((k+1)/m))); d = b-a; o = .04*(k % 2)
            with put(mb, a.x, 0, a.z, 0, 0, -math.degrees(math.atan2(d.z, d.x))):
                for y0, y1 in (((-hw+.03, -.40), (-.40, hw-.03)) if k % 2 else ((-hw+.03, .40), (.40, hw-.03))) if C.lod == 0 else ((-hw+.03, hw-.03),): cut_box(mb, .022, d.length-.022, y0+.02, y1-.02, o, .3, R.uniform(.72, 1.12))
    for sg in (-1, 1):
        with put(mb, sg*hw, 0, 0, 90*sg):                                                          # fianchi: corsi di conci sopra la curva e ghiera
            sp = lambda p, q, sg=sg: (lambda ts: [] if not ts else [((-L*ts, 0) if sg > 0 else (0, L*ts))])(max([k/60 for k in range(61) if und(k/60) <= p+.06] or [0]))
            cut_wall(mb, R, sp, z0, F-.1, .07, .5, (.8, 1.4))
            with tint(mb, HS2): vs = [(s_*(L*k/n)*(-1 if sg > 0 else 1), .02, z) for k in range(n+1) for s_, z in ((1, und(k/n)), (1, F-.1))]; mb.add(vs, [((2*k, 2*k+1, 2*k+3, 2*k+2) if sg > 0 else (2*k, 2*k+2, 2*k+3, 2*k+1)) for k in range(n)], [uv(PLASTER, tri_wave(v[0]*.2), .5) for v in vs], [.6]*len(vs), smooth=False)
            with tint(mb, HS3):
                for k in range(n):
                    a, b = Vector((L*k/n, 0, und(k/n))), Vector((L*(k+1)/n, 0, und((k+1)/n))); d = b-a; an = math.degrees(math.atan2(d.z, d.x)); q = -1 if sg > 0 else 1
                    with put(mb, (a.x if q > 0 else -a.x), 0, a.z, 0, 0, -an if q > 0 else an): cut_box(mb, .004 if q > 0 else .004-d.length, d.length-.004 if q > 0 else -.004, -.20, .05, .46, .52, 1.06-.08*(k % 2))
                cut_box(mb, -L if sg > 0 else 0, 0 if sg > 0 else L, -.16, .03, F-.04, .20, 1.02)  # cornice sotto il corridoio
        with put(mb, sg*(hw-.35), 0, 0), tint(mb, HS3):                                            # mensole d'imposta nel muro
            for k in range(3): cut_box(mb, -.42, .42, -(1.15-.32*k), .02, z0-.02-.34*k, .34, .98-.05*k)
    slab(mb, R, -hw-.14, hw+.14, -L-.05, 0, F)
    for x, y, rz in ((-hw, 0, -90), (hw, -L, 90)):
        with put(mb, x, y, 0, rz):
            w0, w1 = (0, Lc) if rz < 0 else (L-Lc, L)
            with tint(mb, HPL):
                with put(mb, w0, 0, 0): plaster_wall(mb, R, w1-w0, H-F, F)
            with tint(mb, HWD): [beam(mb, R, (w0, z), (w1, z), .17, .18) for z in (F+.10, F+.74, H-.10)]; [beam(mb, R, (lerp(w0, w1, i/6), F+.1), (lerp(w0, w1, i/6), H-.1), .16, .17) for i in range(7)]
            for i in range(6): hold_win(mb, R, lerp(w0, w1, (i+.5)/6), F+1.0, .86, 1.20, True)
    with put(mb, -hw, -Lc, 0):                                                                     # parete della loggia
        with tint(mb, HPL): plaster_wall(mb, R, 2*hw, H-F, F)
        with put(mb, 1.25, -.02, F): win(mb, R, .95, 2.0, frame=HWD, lit=True, box=False)          # porta a vetri accesa: non si apre, da qui non si passa
        with put(mb, 2.85, -.04, F+.85): win(mb, R, .75, 1.1, frame=HWD, lit=True)
    with tint(mb, HWD):
        for sg in (-1, 1):
            log(mb, R, (sg*(hw-.02), -L+.12, F), (sg*(hw-.02), -L+.12, H), .10, wob=.06); log(mb, R, (sg*(hw-.02), -Lc, H-.08), (sg*(hw-.02), -L-.45, H-.08), .09, wob=.06); log(mb, R, (sg*(hw-.02), -L+.12, H-.75), (sg*(hw-.02), -L+.85, H-.1), .06, wob=.05, seg=2)
            for y in (.60, .74, .88): log(mb, R, (sg*(hw+.02), -L*y+.9, F-1.15), (sg*(hw+.10), -L*y, F-.2), .08, wob=.06)
        log(mb, R, (-hw-.15, -L+.12, H-.05), (hw+.15, -L+.12, H-.05), .10, wob=.05)
    iron_rail(mb, R, (-hw+.05, -L+.12, F), (hw-.05, -L+.12, F)); [iron_rail(mb, R, (sg*(hw-.02), -L+.12, F), (sg*(hw-.02), -Lc, F)) for sg in (-1, 1)]
    with put(mb, 0, 0, 0, 90): slate_gable(mb, R, -L-.6, 0, hw+.55, H-.05, H+2.1, HROOF, board=(1, 0))
    with put(mb, 0, -L-.45, H): gable_tri(mb, hw+.1, 1.75, HPL)
    for x, y in ((-1.2, -L+.3), (1.2, -L+.3), (0, -Lc-.7)): lantern(mb, R, x, y, H-.25)
    with put(mb, hw+.05, -3.6, 0, 90): wall_banner(mb, R, 0, F+.35, 3.6, 1.15, -.34)
    hidden_tuft(mb, R, -1., F-.3); b = [((-hw, -L, F-.4), (hw, 0, F)), ((-hw, -Lc, F), (hw, 0, H+1.1)), ((-hw, -L, F), (hw, -L+.2, F+1)), ((-hw, -L, F), (-hw+.15, -Lc, F+1)), ((hw-.15, -L, F), (hw, -Lc, F+1))]
    return mb, b+[((-hw, -L*(k+1)/6, und(k/6)-.02), (hw, -L*k/6, F-.4)) for k in range(6)]


def sv_tower_clock(R):
    """Quadrante della torre della Cancelleria: specchiatura di calcare, cornice dorata e disco d'avorio con tacche e lancette. Nessuna cifra. Fronte a y = 0 verso -Y, asse a z = 0."""
    mb = MB(); r = 1.35
    lbox(mb, -1.75, 1.75, -.10, .5, -1.75, 1.75, 1.04)
    for z_ in (-1.75, 1.62): lbox(mb, -1.92, 1.92, -.26, .5, z_, z_+.20, 1.1)
    with put(mb, 0, -.12, 0, 0, 90):
        with tint(mb, '#C9A050'): lathe(mb, [(r+.16, -.08, .7), (r+.16, .08, 1), (r+.05, .13, 1.15), (r-.02, .06, .8)], PLASTER, n=L3(36, 24, 14))
        with tint(mb, '#FFF2D8'): lathe(mb, [(r+.02, .03, 1.1), (r*.5, .04, 1.2), (0, .04, 1.2)], PLASTER, n=L3(36, 24, 14))
        with tint(mb, '#2A2420'):
            for k in range(12):
                with put(mb, 0, 0, .06, 30*k): plank(mb, R, (r*.82, 0, 0), (.26 if k % 3 == 0 else .16, .10 if k % 3 == 0 else .06, .03), long=0, bev=.002)
            for a, l, w in ((62, .66, .09), (-25, .44, .13)):
                with put(mb, 0, 0, .10, a): plank(mb, R, (l*r/2-.06, 0, 0), (l*r+.16, w, .03), long=0, bev=.004)
            lathe(mb, [(.11, .05, .8), (.10, .15, 1.1), (0, .16, 1)], PLASTER, n=L3(12, 8, 6))
    hidden_tuft(mb, R, 0, -.4)
    return mb, []


def sv_canal_rail(R):
    """Canale del primo tratto del viale (tavola 07), modulo di 4 m lungo Y: cimasa bassa a filo della strada, colonnina di ghisa ogni 4 m, due paletti e due correnti.
    Dal viale si vede l'acqua, cosa che il parapetto di calcare impediva. Stessa pianta e stesse collisioni di hold_canal_400."""
    mb = MB(); Lh = 2.; a = CW/2
    for sg in (-1, 1):
        x = sg*a; f = [(x, -Lh, -CD), (x, Lh, -CD), (x, Lh, .02), (x, -Lh, .02)]
        lface(mb, f if sg < 0 else f[::-1], [.40, .40, .85, .85] if sg < 0 else [.85, .85, .40, .40], 'yz')
        n = L3(4, 3, 2)
        for i in range(n): lbox(mb, *sorted((sg*(a-.08), sg*(a+.44))), lerp(-Lh, Lh, i/n)+.006, lerp(-Lh, Lh, (i+1)/n)-.006, -.06, .10, .86+.07*(i % 2))
        X = sg*(a+.20)
        with tint(mb, KIRON):
            with put(mb, X, -Lh+.2, .10): lathe(mb, [(.15, 0, .7), (.15, .07, .9), (.10, .13, .9), (.09, .84, 1.), (.13, .88, 1.1), (.13, .95, 1.1), (.05, 1.02, 1.1), (0, 1.03, 1.1)], PLASTER, n=L3(12, 8, 6))
            for y in (-.47, .87): rod(mb, R, (X, y, .08), (X, y, .92), .026)
            for z in (.50, .90): rod(mb, R, (X, -Lh, z), (X, Lh, z), .022)
    quad(mb, [(-a, -Lh, -CD), (a, -Lh, -CD), (a, Lh, -CD), (-a, Lh, -CD)], PLASTER, .2)
    tufts_at(mb, R, -a-.42, -a-.2, -Lh, Lh, .04, L3(5, 3, 1))
    return mb, [((sg*a-(0 if sg > 0 else .5), -Lh, -CD), (sg*a+(.5 if sg > 0 else 0), Lh, .05)) for sg in (-1, 1)]+[((-a, -Lh, -CD-.2), (a, Lh, -CD))]


_cb = open(f"{HERE}/canal204.py").read()
_cb = _cb[_cb.index("def canal_204(kind):"):_cb.index("def barge(R):")].split("\n")
_cb = [q for i, q in enumerate(_cb) if not any(w in t for t, k in ((_cb[j], i-j) for j in range(max(0, i-3), i+1)) for w, n in (("L3(14, 9, 0)", 1), ("in range(L3(6, 4, 2)):", 2), ("# piloni", 3)) if k <= n)]
_cb = "\n".join("                    pass" if "stone_post(mb, sg*(a+.17), s2*" in q else q for q in _cb)
exec(compile(_cb.replace("def canal_204(kind):", "def sv_canal_bridge(kind):"), "sv_canal_bridge", "exec"), globals())


def sv_bridge_rail(R):
    """Ponticello del primo tratto del viale: l'arco di calcare di hold_canal_400_bridge con la ringhiera di ferro della tavola 07 al posto di balaustre, lanterne e stendardi."""
    mb, b = sv_canal_bridge('bridge')(R); a = CW/2; E_ = a+.7; bw = 1.38; up = lambda x: .08+.42*(1-(x/E_)**2); post = [(.15, 0, .7), (.15, .07, .9), (.10, .13, .9), (.09, .84, 1.), (.13, .88, 1.1), (.13, .95, 1.1), (.05, 1.02, 1.1), (0, 1.03, 1.1)]
    with tint(mb, KIRON):
        for sg in (-1, 1):
            n = L3(6, 6, 4); X = [lerp(-E_, E_, i/n) for i in range(n+1)]
            for z in (.50, .90): [rod(mb, R, (p, sg*bw, up(p)+z), (q, sg*bw, up(q)+z), .022) for p, q in zip(X, X[1:])]
            for p in X[1:-1]: rod(mb, R, (p, sg*bw, up(p)-.02), (p, sg*bw, up(p)+.92), .026)
            for sx in (-1, 1):
                with put(mb, sx*E_, sg*bw, .05): lathe(mb, post, PLASTER, n=L3(12, 8, 6))
                for z in (.50, .90): rod(mb, R, (sx*(a+.20), sg*2., z), (sx*(a+.20), sg*bw, z), .022); rod(mb, R, (sx*(a+.20), sg*bw, z), (sx*E_, sg*bw, z+.08), .022)
    return mb, b


LATE.update({**{f"hold_palazzo_800_{k}5": grey(weathered(sv_high_palazzo(k), .35, .7)) for k in "acf"}, "hold_sky_gallery_long": grey(weathered(sv_long_gallery, .35, .7)), "hold_chancellery_clock": sv_tower_clock, "hold_canal_400_rail": sv_canal_rail, "hold_canal_400_rail_bridge": sv_bridge_rail})
