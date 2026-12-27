# Il rio che alimenta la sorgente dell'erbolaria (tavola estensione 4): un pendio basso di terra e muschio che nasce
# dal terreno, pochi massi incastrati, alveo scavato e tre salti. Scende verso -Y e finisce dietro il masso della pozza.
# Le facce d'acqua sono "M_cedar_water": nel gioco prendono l'acqua dei fiumi (kit_library.gd).
# Solidi tutti nella superficie moss_stone. La sua texture e' un muro di ciottoli: stesa a ripetizione fa il "mucchio
# di sassi", quindi qui le UV stanno dentro UN ciottolo dipinto (un masso = un ciottolo col suo muschio) e il colore
# di terra, muschio e pietra lo danno le tinte dei vertici.
CAS_WATER = ((1.60, 1.15), (1.00, 1.15), (.42, 1.15), (.30, 1.07), (.22, .92), (-.30, .92), (-.88, .92), (-1.00, .84), (-1.08, .70),
             (-1.65, .70), (-2.23, .70), (-2.35, .62), (-2.43, .48), (-3.00, .48), (-3.45, .47), (-3.60, .28))   # (y, quota)
CAS_CREST = ((-3.75, -.35), (-3.45, .48), (-2.3, .76), (-.95, .98), (.35, 1.16), (1.5, 1.20), (2.15, .80), (2.75, -.35))
CAS_WIDTH = ((-3.75, 1.40), (-2.7, 1.95), (-1.2, 2.55), (.4, 2.35), (1.6, 2.15), (2.75, 1.35))
CAS_COBBLES = ((.486, .836, .085), (.286, .471, .082), (.671, .586, .076), (.714, .093, .080), (.193, .586, .072))   # (u, v, raggio) nella texture
CAS_EARTH, CAS_GREEN, CAS_DEEP, CAS_WET, CAS_STONE = (.66, .37, .17), (.44, .84, .11), (.28, .58, .09), (.34, .36, .27), (.92, .95, .92)


def cas_slot():
    for i, m in enumerate(MATS):
        if m.name == "M_cedar_water":
            return i
    m = bpy.data.materials.new("M_cedar_water")
    m.use_nodes = True
    MATS.append(m)
    return len(MATS) - 1


def cas_curve(table, y):
    if y <= table[0][0]:
        return table[0][1]
    for (a, va), (b, vb) in zip(table, table[1:]):
        if y <= b:
            return lerp(va, vb, (y - a) / (b - a))
    return table[-1][1]


def cas_sway(y):
    return .24 * math.sin(y * 1.15 + .4)


def cas_half(y):
    pinch = max(0.0, 1 - min(abs(y - lip) for lip in (.30, -1.0, -2.35)) / .55)
    return .50 - .24 * pinch + .04 * math.sin(y * 3.1)


def cas_level(y):
    """Quota dello specchio sopra quel tratto di alveo."""
    return 1.15 if y > .33 else .92 if y > -.97 else .70 if y > -2.32 else .48


def cas_width(y, side):
    return cas_curve(CAS_WIDTH, y) * (1 + .30 * n3((y * 1.5, side * 2.0, 3.0), 1.))


def cas_ground(x, y):
    """Quota del pendio: dorso basso, bordi interrati, alveo scavato con le sponde appena sopra l'acqua."""
    d = abs(x - cas_sway(y))
    W = cas_width(y, 1 if x > cas_sway(y) else -1)
    s = min(1.0, max(0.0, (d / W - .22) / .78))
    z = -.35 + (cas_curve(CAS_CREST, y) + .35) * (1 - s * s * (3 - 2 * s))
    z += .09 * n3((x * 1.4, y * 1.4, 0), 1.) * (1 - s)
    if -3.55 <= y <= 1.7:
        w, hw = cas_level(y), cas_half(y)
        if d <= hw * 1.05:
            return w - .15 + .20 * (d / hw) ** 4
        lip = w + .11 - max(0.0, d - hw - .28) * .8
        z = max(z, lip)
        if d > hw + .28:                                               # fianchi dolci: mai una parete al bordo
            z = min(z, max(-.35 + (W - d) * .85, w + .11 - (d - hw - .28) * 1.1))
    return z


def cas_paint(mb, f0, colour, cobble=None, centre=None, size=None):
    """Facce da f0 in moss_stone: UV dentro un ciottolo della texture e colore per vertice (colour(punto))."""
    slot = cs_slot('moss_stone', None)
    cu, cv, r = cobble or CAS_COBBLES[0]
    for fi in range(f0, len(mb.f)):
        p = [mb.v[i] for i in mb.f[fi]]
        if centre is None:                                             # pendio: la parte liscia del ciottolo, a specchio
            uvs = [(cu + (tri_wave(q.x / 2.6) - .5) * r, cv + (tri_wave(q.y / 2.6) - .5) * r) for q in p]
        else:                                                          # masso: un ciottolo intero avvolto
            n = (p[1] - p[0]).cross(p[-1] - p[0])
            rel = [Vector(((q.x - centre.x) / size[0], (q.y - centre.y) / size[1], (q.z - centre.z) / size[2])) * 2 for q in p]
            a, b = (0, 1) if abs(n.z) >= max(abs(n.x), abs(n.y)) else (1, 2) if abs(n.x) >= abs(n.y) else (0, 2)
            uvs = [(cu + q[a] * r * .92, cv + q[b] * r * .92) for q in rel]
        mb.uv[fi], mb.m[fi] = uvs, slot
        for i in mb.f[fi]:
            mb.c[i] = colour(mb.v[i])


def cas_mix(a, b, t):
    t = min(1.0, max(0.0, t))
    return tuple(lerp(i, j, t) for i, j in zip(a, b))


def cas_bank_colour(p):
    d = abs(p.x - cas_sway(p.y))
    moss = cas_mix(CAS_DEEP, CAS_GREEN, .5 + 1.3 * n3((p.x * 1.9, p.y * 1.9, 5), 1.))
    c = cas_mix(moss, CAS_EARTH, (n3((p.x * 1.1, p.y * 1.1, 11), 1.) - .02) * 3.5 + max(0.0, .16 - p.z) * 4)
    if -3.55 <= p.y <= 1.7 and d < cas_half(p.y) * 1.2:
        c = CAS_WET
    return c


def cas_rows():
    rows = (-3.75, -3.50, -3.10, -2.70, -2.37, -2.25, -1.90, -1.60, -1.30, -1.02, -.90, -.55, -.15, .27, .39, .75, 1.15, 1.50, 1.85, 2.15, 2.45, 2.75)
    return rows


def cas_columns(y, full):
    hw, c = cas_half(y), cas_sway(y)
    out = []
    for side in (-1, 1):
        W, a = cas_width(y, side), hw + .26
        steps = [hw * .5, hw, a, a + (W - a) * .34, a + (W - a) * .68, W] if full else [hw, a + (W - a) * .34, W]
        xs = [c + side * q for q in steps]
        out = xs[::-1] + [c] if side < 0 else out + xs
    return out


def cas_bank(full):
    """Griglia del pendio: (vertici, facce). L'anello esterno resta sotto terra."""
    rows = cas_rows()
    grid = [[(x, y, cas_ground(x, y)) for x in cas_columns(y, full)] for y in rows]
    n = len(grid[0])
    for j, row in enumerate(grid):
        for i, (x, y, z) in enumerate(row):
            if i in (0, n - 1) or j in (0, len(rows) - 1):
                row[i] = (x, y, -.35)
    vs = [p for row in grid for p in row]
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n - 1)]
    return vs, fs


def cas_rock(mb, R, c, s, rz=None, cobble=None):
    """Masso muschiato: pietra grigia col dorso verde."""
    f0 = len(mb.f)
    hb_rock(mb, R, c, s, '#8A949A', R.uniform(0, 180) if rz is None else rz, p=2.6, rough=.17, n=L3(11, 9, 6), m=L3(7, 6, 4))
    top = lambda p: (p.z - c[2]) / (s[2] * .5) + .7 * n3((p.x * 3, p.y * 3, p.z * 3), 1.)
    colour = lambda p: cas_mix(cas_mix(CAS_WET, CAS_STONE, (p.z - c[2]) / s[2] + .8), CAS_GREEN, (top(p) - .25) * 2.4)
    cas_paint(mb, f0, colour, cobble or R.choice(CAS_COBBLES), Vector(c), s)


def cas_stream(mb):
    """Un nastro solo dalla sorgente alla pozza; u attraverso, v lungo il flusso, normali in alto."""
    pts = CAS_WATER if C.lod < 2 else CAS_WATER[::2] + CAS_WATER[-1:]
    vs, uvs, run, last = [], [], 0.0, None
    for y, z in pts:
        if last:
            run += math.hypot(y - last[0], z - last[1])
        last = (y, z)
        hw = cas_half(y) * (1.04 if abs(z - cas_level(y)) < .01 else .80)
        for u, side in enumerate((-1, 1)):
            vs.append((cas_sway(y) + side * hw, y, z))
            uvs.append((u, run / 2))
    mb.add(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pts) - 1)], uvs, [1.0] * len(vs), mat=cas_slot(), smooth=False)


def forest_cascade(R):
    """Rio nel pendio: banco di terra e muschio largo 4,5 m e alto meno di 1,4, pochi massi incastrati, tre salti."""
    mb = MB()
    f0 = len(mb.f)
    vs, fs = cas_bank(C.lod < 2)
    mb.add(vs, fs, [(0, 0)] * len(vs), [1.0] * len(vs))
    cas_paint(mb, f0, cas_bank_colour)
    cas_stream(mb)
    # massi grandi: (scostamento dall'alveo, y, misure); il centro sta poco sopra il pendio, il resto e' incastrato
    big = ((-.05, 1.98, (1.45, 1.00, .80)), (-1.02, 1.45, (1.00, .90, .66)), (1.12, 1.05, (1.05, .85, .62)), (.90, .28, (.80, .72, .56)),
           (-.86, -1.02, (.84, .76, .54)), (.86, -2.34, (.74, .70, .50)), (-1.55, -.20, (.92, .76, .52)), (1.62, -1.20, (.70, .62, .42)),
           (-.82, -3.12, (.66, .62, .50)), (.82, -3.22, (.60, .56, .44)))
    for k, (dx, y, s) in enumerate(big):
        x = cas_sway(y) + dx
        ground = cas_ground(x, y) if k else 1.0
        cas_rock(mb, R, (x, y, min(ground + s[2] * .10, (1.18 if k else 1.34) - s[2] / 2)), s, R.uniform(-25, 25), CAS_COBBLES[k % len(CAS_COBBLES)])
    # pietre ai salti e sassi nell'alveo
    for lip in (.33, -.97, -2.32):
        for side in (-1, 1):
            s = R.uniform(.30, .40)
            y = lip + R.uniform(-.06, .06)
            cas_rock(mb, R, (cas_sway(y) + side * (cas_half(y) + s * .30), y, cas_level(y + .2) - .05), (s, s * .95, s * .8))
    for i in range(L3(12, 7, 0)):
        y = -3.3 + 4.5 * (i + R.random() * .6) / L3(12, 7, 1)
        s = R.uniform(.12, .24)
        cas_rock(mb, R, (cas_sway(y) + R.uniform(-.7, .7) * cas_half(y), y, cas_level(y) - .06), (s, s * .85, s * .6))
    # cuscini di muschio sulle sponde e a lingue sul bordo, dove il banco entra nel terreno
    for i in range(L3(58, 26, 0)):
        side = -1 if i % 2 else 1
        y = R.uniform(-3.4, 2.4)
        W = cas_width(y, side)
        d = cas_half(y) + R.uniform(.02, .28) if i % 3 == 0 else W * R.uniform(.62, .98)
        x = cas_sway(y) + side * d
        f1 = len(mb.f)
        hb_moss(mb, R, (x, y, max(-.03, cas_ground(x, y) - .03)), R.uniform(.10, .22))
        tone = R.choice((CAS_GREEN, CAS_DEEP, (.55, .82, .12), (.36, .72, .10)))
        cas_paint(mb, f1, lambda p, t=tone: t)
    # ciuffi sui bordi e lungo l'acqua, felci ai fianchi
    for i in range(L3(38, 24, 10)):
        side = -1 if i % 2 else 1
        y = -3.35 + 5.9 * (i + R.random()) / L3(38, 24, 10)
        W = cas_width(y, side)
        d = cas_half(y) + R.uniform(.16, .34) if i % 4 == 0 else W * R.uniform(.70, 1.02)
        x = cas_sway(y) + side * d
        z = min(1.10, max(0.0, cas_ground(x, y)) - .03)
        for _ in range(L3(12, 5, 3)):
            blade(mb, R, (x + R.gauss(0, .08), y + R.gauss(0, .07), z), R.uniform(.12, .28), .03 * L3(1, 1.8, 2.8), R.uniform(.3, .8), R.uniform(0, 6.28), R.choice((0, 1, 1, 3)), .6)
    for x, y, s in ((-1.45, 1.05, .60), (-1.90, -.75, .66), (-1.30, -1.95, .52), (-1.15, -2.95, .46), (-.85, 2.40, .44),
                    (1.60, .60, .58), (1.55, -.45, .62), (1.40, -2.05, .54), (1.10, -2.95, .46), (.95, 2.30, .48)):
        fern(mb, R, x, y, min(1.10, max(0.0, cas_ground(x, y)) - .02), s, 6)
    cp_seed(mb)
    # collisione: il pendio stesso, a maglia rada (si sale da ogni lato), piu' il masso della sorgente
    vs, fs = cas_bank(False)
    return mb, [('mesh', vs, fs), ((cas_sway(1.98) - .60, 1.55, .40), (cas_sway(1.98) + .60, 2.40, 1.25), 'rot', 0)]


CASCADE = {"forest_cascade": forest_cascade}
BARE.add("forest_cascade")
