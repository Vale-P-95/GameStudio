# La cascata della spaccatura (tavola 103) con l'acqua: ridefinisce forest_fall_cleft di cedar_flora.py.
# Lama che salta dal labbro (0, 0.55, 5.0), polla a z = 0.22, veli bianchi e schiuma. Le facce "M_cedar_water"
# nel gioco prendono l'acqua dei fiumi (kit_library.gd); i veli sono geometria opaca a doppia faccia, senza contorno.
# Va caricato dopo cedar_flora.py (e dentro build.py prima del ciclo di costruzione).
FALL_Z, FALL_POOL = 5.0, .22
FALL_WHITE = ('#EEF6F0', '#D6ECE6', '#BCDDD8')


def fall_slot():
    for i, m in enumerate(MATS):
        if m.name == "M_cedar_water":
            return i
    m = bpy.data.materials.new("M_cedar_water")
    m.use_nodes = True
    MATS.append(m)
    return len(MATS) - 1


def fall_water(mb, rows):
    """Superficie d'acqua da righe di punti (stessa lunghezza), dall'alto verso il basso: u attraverso, v lungo il flusso."""
    n, k = len(rows), len(rows[0])
    run = [0.0]
    for i in range(1, n):
        run.append(run[-1] + (Vector(rows[i][k // 2]) - Vector(rows[i - 1][k // 2])).length)
    mb.add([p for row in rows for p in row],
           [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)],
           [(j / (k - 1), run[i] / 2) for i in range(n) for j in range(k)], [1.0] * (n * k), mat=fall_slot())


def fall_at(u, t, off=0.0):
    """Punto della lama: u da -1 a 1 attraverso, t da 0 (labbro) a 1 (polla). Si allarga e si bomba scendendo."""
    half = .40 + .16 * t
    y = .55 - .50 * math.sqrt(t) - .10 * (1 - u * u) - off
    return Vector((u * half, y, FALL_Z - (FALL_Z - FALL_POOL) * t ** 1.25))


def fall_streak(mb, R, u, t0, t1, w, col, off):
    """Velo bianco appuntito che corre lungo la lama."""
    m = L3(8, 4, 2)
    ph = R.uniform(0, 6.28)
    P_ = []
    for i in range(m + 1):
        s = i / m
        t = t0 + (t1 - t0) * s
        c = u + .05 * math.sin(ph + s * 5.0)
        half = w * math.sin(math.pi * (.08 + .86 * s)) / (.40 + .16 * t)
        P_.append((fall_at(c - half, t, off), fall_at(c + half, t, off)))
    for (a, b), (c, d) in zip(P_, P_[1:]):
        fl_tri(mb, [a, b, d, c], col, shades=(1.0, 1.0, .96, .96))


def fall_cedar(mb, R, rg, sg):
    """Un cedro dello sperone: tronco, quattro radici che scendono sulla roccia, pochi palchi."""
    cx = sg * 2.3
    fl_bark(mb, R, (cx, 1.0, 1.3), (cx + sg * .15, 1.15, 6.6), .72, .46, caps=(0, 0), seg=L3(3, 2, 1))
    fl_bark(mb, R, (cx + sg * .15, 1.15, 6.55), (cx + sg * .22, 1.2, 9.4), .46, .04, caps=(0, 0), seg=L3(2, 1, 1))
    for k, (P_, r0) in enumerate((
            ([(cx - sg * .3, .5, 3.0), (cx - sg * .8, .0, 2.2), (sg * 1.3, -.3, 1.3), (sg * 1.0, -.75, .4), (sg * .75, -1.1, -.1)], .25),
            ([(cx, .4, 2.9), (cx + sg * .3, -.2, 1.8), (cx + sg * .1, -.6, .9), (cx + sg * .5, -1.15, -.15)], .29),
            ([(cx + sg * .4, .8, 2.7), (cx + sg * 1.0, .4, 1.5), (cx + sg * 1.25, -.1, .6), (cx + sg * 1.8, -.5, -.15)], .22),
            ([(cx - sg * .5, .8, 5.6), (sg * 1.0, .6, 5.1), (sg * .62, .55, 4.2), (sg * .75, .4, 3.0)], .17))):
        great_root(mb, P_, lambda t, r0=r0: r0 * (1.15 - .8 * t), L3(7, 6, 4), L3(10, 7, 4), r0 * 90 + k * 3 + sg)
    n = L3(11, 9, 7)
    for i in range(n):
        a = 2.39996 * i + sg
        z_ = 5.3 + i * 4.1 / n
        l = 2.0 * (1 - i / (n * 1.3))
        fl_pad(mb, rg, (cx + sg * .17 + math.cos(a) * .22, 1.15 + math.sin(a) * .22, z_), a, l * rg.uniform(.9, 1.15), .36)
    for i in range(3):
        fl_pad(mb, rg, (cx + sg * .22, 1.2, 9.25), i * 2.1, .6, .3)


def fall_cleft(R):
    """Spaccatura della cascata: due speroni con un cedro ciascuno, lama d'acqua dal labbro (0, 0.55, 5.0) e polla a z = 0.22."""
    mb = MB()
    rg = st_sub(R)
    B = []
    ST_CFG.update(dens=.9, cap=3, drapes=0, leaf=.2)
    for sg in (-1, 1):
        for pos, size in (((1.45, .9, -.2), (1.7, 1.9, 2.3)), ((1.25, 1.15, 1.95), (1.35, 1.5, 1.9)), ((1.15, 1.35, 3.7), (1.1, 1.2, 1.6)),
                          ((2.6, .55, -.2), (1.3, 1.5, 1.4)), ((2.35, .2, -.2), (1.0, 1.0, .75))):
            B.append(fl_rock(mb, R, (sg * pos[0], pos[1], pos[2]), size, rz=sg * rg.uniform(-9, 9), moss=.3, cuts=4))
        for x, y, z, r in ((1.0, .1, 1.95, .5), (.85, .4, 3.75, .42), (2.6, -.15, 1.18, .48), (1.5, .55, 3.8, .45)):
            fl_mossball(mb, R, (sg * x, y, z), r, .2, .2)
        for pos, size in (((1.3, -.45, -.2), (.8, .7, .85)), ((2.15, -.55, -.2), (.95, .75, .65))):   # massi muschiati al piede delle radici
            fl_rock(mb, R, (sg * pos[0], pos[1], pos[2]), size, rz=sg * rg.uniform(-30, 30), moss=.8, cuts=2)
        fall_cedar(mb, R, rg, sg)
    fl_rock(mb, R, (0, 1.55, -.2), (1.7, .9, 5.15), moss=0, cuts=4, col='#2E3448')          # parete bagnata dietro il getto
    B.append(fl_rock(mb, R, (0, 1.05, 4.4), (1.1, .9, .55), moss=.1, cuts=2, col='#3E465C'))  # labbro
    for i in range(13):                                                                    # orlo della polla
        a = math.pi * (1.04 + .92 * i / 12)
        if i == 6:                                                                         # varco dello scolo verso il torrente
            continue
        fl_rock(mb, R, (math.cos(a) * 2.35, .25 + math.sin(a) * 2.0, -.14), (rg.uniform(.55, .8), rg.uniform(.38, .5), rg.uniform(.28, .42)),
                rz=math.degrees(a) + 90, moss=.35, cuts=3)
    fl_pebbles(mb, R, -1.4, 1.4, -1.0, .7, -.02, 14)
    # --- acqua: rivolo sul labbro, lama, polla
    fall_water(mb, [[(x, y, FALL_Z + .02) for x in (-.36, 0, .36)] for y in (1.35, .9)] + [[tuple(fall_at(u, 0)) for u in (-1, 0, 1)]])
    m, k = L3(14, 7, 4), L3(5, 3, 3)
    fall_water(mb, [[tuple(fall_at(2 * j / (k - 1) - 1, i / m)) for j in range(k)] for i in range(m + 1)])
    n = L3(18, 12, 8)                                                                      # polla: mezza ellisse davanti, chiusa sotto le rocce
    rim = [(math.cos(math.pi * (1 + i / n)) * 2.2, .25 + math.sin(math.pi * (1 + i / n)) * 1.85, FALL_POOL) for i in range(n + 1)]
    back = [(x, .9 + .2 * (1 - (x / 2.2) ** 2), FALL_POOL) for x, _, _ in rim]
    mid = [(a[0], (a[1] + b[1]) / 2, FALL_POOL) for a, b in zip(rim, back)]
    o = fall_slot()
    V = back + mid + rim
    w = n + 1
    mb.add(V, [(r * w + i, (r + 1) * w + i, (r + 1) * w + i + 1, r * w + i + 1) for r in range(2) for i in range(n)],
           [(.5 + p[0] / 5.5, (1.2 - p[1]) / 2) for p in V], [1.0] * len(V), mat=o)
    # --- veli bianchi lungo la caduta
    wr = st_sub(R)
    for i in range(L3(9, 6, 4)):                                                           # fili lunghi
        u = -.82 + 1.64 * i / (L3(9, 6, 4) - 1) + wr.uniform(-.07, .07)
        fall_streak(mb, wr, u, wr.uniform(.0, .12), wr.uniform(.72, 1.0), wr.uniform(.035, .075), FALL_WHITE[i % 3], .015)
    for i in range(L3(16, 8, 0)):                                                          # strappi corti, fitti in basso
        t = wr.uniform(.15, .75)
        fall_streak(mb, wr, wr.uniform(-.88, .88), t, min(1.0, t + wr.uniform(.18, .4)), wr.uniform(.02, .05), FALL_WHITE[wr.randrange(3)], .03)
    fall_streak(mb, wr, 0, .0, .3, .24, FALL_WHITE[1], .008)                                # cuore chiaro sul ciglio
    fall_streak(mb, wr, -.05, .55, 1.0, .3, FALL_WHITE[0], .01)
    # --- schiuma al piede: ciuffi bassi e anelli che si allargano
    foot = fall_at(0, 1)
    for i in range(L3(16, 9, 4)):
        a = wr.uniform(0, 6.28)
        r = wr.random() ** .7
        c = Vector((foot.x + math.cos(a) * .72 * r, foot.y + math.sin(a) * .34 * r - .05, FALL_POOL))
        s = wr.uniform(.09, .2) * (1.3 - r)
        top = c + Vector((0, 0, s * wr.uniform(.9, 2.0)))
        ring = [c + Vector((math.cos(q) * s, math.sin(q) * s * .8, .004)) for q in (0, 1.57, 3.14, 4.71)]
        for j in range(4):
            fl_tri(mb, [ring[j], ring[(j + 1) % 4], top], FALL_WHITE[i % 2], shades=(.9, .9, 1.1))
    for rr, col in ((.82, FALL_WHITE[1]), (1.15, FALL_WHITE[2])):
        q = L3(18, 12, 8)
        for i in range(q):
            if (i + int(rr * 10)) % 3 == 0:
                continue
            p = [Vector((math.cos(a) * r, foot.y - .05 + math.sin(a) * r * .62, FALL_POOL + .006))
                 for a, r in ((math.pi * (1 + i / q), rr), (math.pi * (1 + (i + .8) / q), rr), (math.pi * (1 + (i + .8) / q), rr + .055), (math.pi * (1 + i / q), rr + .055))]
            fl_tri(mb, p, col)
    with tint(mb, FL_WOOD):
        log(mb, st_sub(R), (-2.7, -1.45, .24), (-.6, -2.0, .18), .17, .15)
    st_ferns(mb, R, [(-2.9, -.9, 0, .8), (2.8, -1.0, 0, .75), (-1.3, -.15, 1.95, .5), (1.35, -.1, 1.95, .55)])
    st_grass(mb, R, [(-2.2, -1.3), (1.2, -1.7), (2.3, -1.2), (3.2, -.2)], 1.1)       # non fl_tuft: floe_tools.py la ridefinisce
    return mb, [((-3.3, .1, -.2), (-.6, 1.9, 3.8)), ((.6, .1, -.2), (3.3, 1.9, 3.8)), ((-.6, 1.1, -.2), (.6, 2.0, 4.9))]


BARE.add("forest_fall_cleft")
FLORA["forest_fall_cleft"] = fl_piece(fall_cleft, 7300 + 14 * 23)   # stesso posto e stesso seme: gli altri pezzi non cambiano
if "ALL" in globals() and "forest_fall_cleft" in ALL:
    ALL["forest_fall_cleft"] = FLORA["forest_fall_cleft"]
