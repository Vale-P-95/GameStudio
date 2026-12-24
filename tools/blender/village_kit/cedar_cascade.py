# Il rio che alimenta la sorgente dell'erbolaria (tavola estensione 4): cascatelle fra massi muschiati.
# Scende verso -Y e finisce dietro il masso della pozza. Le facce d'acqua sono "M_cedar_water":
# nel gioco prendono l'acqua dei fiumi (kit_library.gd).
CAS_STEPS = ((-2.9, .30), (-1.35, .72), (.15, 1.18), (1.65, 1.66), (2.75, 1.90))   # (y del ciglio, quota dell'acqua a monte del ciglio precedente)
CAS_MOSS_ROCK = ('#8A949A', '#7E8A8A', '#969C94', '#748A72')


def cas_slot():
    for i, m in enumerate(MATS):
        if m.name == "M_cedar_water":
            return i
    m = bpy.data.materials.new("M_cedar_water")
    m.use_nodes = True
    MATS.append(m)
    return len(MATS) - 1


def cas_water(mb, pts_left, pts_right):
    """Striscia d'acqua fra due bordi; u attraverso, v lungo il flusso."""
    n = len(pts_left)
    vs = [p for pair in zip(pts_left, pts_right) for p in pair]
    run = [0.0]
    for i in range(1, n):
        run.append(run[-1] + (Vector(pts_left[i]) - Vector(pts_left[i - 1])).length)
    uvs = [(u, run[i] / 2) for i in range(n) for u in (0, 1)]
    mb.add(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], uvs, [1.0] * len(vs), mat=cas_slot())


def cas_rock(mb, R, c, s, moss=True):
    with surf(mb, 'moss_stone', None, 1.6):
        hb_rock(mb, R, c, s, R.choice(CAS_MOSS_ROCK), R.uniform(0, 180), p=2.7, rough=.16, n=L3(11, 8, 5), m=L3(7, 5, 3))
    if moss and C.lod < 2:
        hb_moss_patch(mb, R, c[0], c[1], c[2] + s[2] * .42, s[0] * .30, s[1] * .30, 8, .11)


def forest_cascade(R):
    """Rio a gradoni: quattro salti, specchi d'acqua fra i massi, felci sulle rive."""
    mb = MB()
    sway = lambda y: .28 * math.sin(y * 1.25 + .4)
    half = lambda y: .46 + .14 * math.sin(y * 2.3)
    lips = [s[0] for s in CAS_STEPS]
    water = (.14, .52, .98, 1.44, 1.90)                                          # quota di ogni specchio
    ends = lips + [3.5]
    for i in range(5):
        y0, y1, z = (lips[i] if i else -3.5), ends[i + 1] if i < 4 else 3.3, water[i]
        if i:
            y0 = lips[i]
        else:
            y1 = lips[1]
        k = L3(7, 5, 3)
        ys = [y1 + (y0 - y1) * j / (k - 1) for j in range(k)]                    # dall'alto verso il basso
        cas_water(mb, [(sway(y) - half(y), y, z) for y in ys], [(sway(y) + half(y), y, z) for y in ys])
        # letto di roccia sotto lo specchio e rive
        for y in ys[::2]:
            cas_rock(mb, R, (sway(y), y, z - .42), (1.5, .75, .62), False)
            for side in (-1, 1):
                w = R.uniform(.62, .95)
                x = sway(y) + side * (half(y) + w * .40)
                cas_rock(mb, R, (x, y + R.uniform(-.2, .2), z - .02), (w, w * R.uniform(.8, 1.1), w * R.uniform(.6, .85)))
                if z > .5:
                    cas_rock(mb, R, (x + side * R.uniform(.25, .5), y, z * .42), (1.0, .9, z * .95), False)
        if i:                                                                    # il salto verso lo specchio di sotto
            lip, low = lips[i], water[i - 1]
            k = L3(6, 4, 3)
            drop = [(lip - .34 * math.sin(j / (k - 1) * 1.5708), z - (z - low) * (j / (k - 1)) ** 1.7) for j in range(k)]
            cas_water(mb, [(sway(lip) - half(lip) * .82, y, q) for y, q in drop], [(sway(lip) + half(lip) * .82, y, q) for y, q in drop])
            for _ in range(L3(11, 6, 0)):                                        # schiuma ai piedi
                fx = sway(lip) + R.uniform(-.8, .8) * half(lip)
                s = R.uniform(.07, .17)
                with tint(mb, '#E4EFEA'):
                    hb_rock(mb, R, (fx, lip - .38 - R.uniform(0, .16), low), (s, s, s * .45), '#E4EFEA', R.uniform(0, 180), p=2.0, n=L3(6, 5, 4), m=L3(4, 3, 2))
    for x, y, s in ((-.45, 3.45, 1.5), (.75, 3.35, 1.2), (.1, 3.75, 1.7)):          # la bocca da cui esce
        cas_rock(mb, R, (x, y, 1.75), (s, s * .85, s * .8))
    for side in (-1, 1):
        for y in (-2.3, -.6, 1.1, 2.6):
            z = max(0, (y + 2.9) / 5.6 * 1.6)
            fern(mb, R, side * (1.45 + R.uniform(0, .3)), y + R.uniform(-.3, .3), z * .6, R.uniform(.4, .6), 5)
            hx_plant(mb, R, side * 1.15, y + .5, z, .18, .26, R.choice((2, 3, 4)))
    cp_grass(mb, R, [(x * s, y) for s in (-1, 1) for x, y in ((1.6, -2.8), (1.75, -1.4), (1.8, .4), (1.6, 2.0))], .5)
    return mb, [((-1.7, -2.6, 0), (-.7, 3.9, 1.2)), ((.7, -2.6, 0), (1.7, 3.9, 1.2)), ((-.7, 1.6, 0), (.7, 3.9, 1.6))]


CASCADE = {"forest_cascade": forest_cascade}
BARE.add("forest_cascade")
