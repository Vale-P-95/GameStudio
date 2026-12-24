"""Le otto macchine delle tavole 222-223 (approvate il 24/12/2026), con le parti mobili in file separati.
Quota 0 = suolo, fronte verso -Y, metri. La funzione di gioco di ciascuna e' in design/mechanics/macchine.md.

Ogni parte mobile e' un MB a se', disegnato attorno al suo perno e registrato con `mover`: il kit la esporta come
`<macchina>_part_<nome>.glb` e scrive in stats.json perno, asse, tipo di moto, corsa ed eventuale parte che la porta."""

MOVERS = []
SLATE, VERMIL, BRONZE, BRONZEG, INKBLUE, STONEG = '#6C7FA3', '#C8452F', '#B98C48', '#5E9C86', '#2E3A5A', '#8E8C86'
HIDEW, FNIGHT, BONEC, SNOWC, THATCHC, RUSTC = '#DCD6C4', '#2F4C7A', '#D9D2BC', '#EEF4F8', '#C9A961', '#8A5A3A'


# ---- materiali veri (superfici 4K condivise): il colore di ogni pezzo dice di che cosa e' fatto ----
MATTERS = json.load(open(f"{HERE}/../../../src/levels/machines/materials.json"))
_COLOURS = {
    'ink': '#0E0C18 #12101A #15141C #1A1A22 #4A4652 #6A6670',
    'iron': '#4A4A52 #2E2E36 #4A4E5C #5A5E6A #6B7182', 'rust': '#8A5A3A',
    'brass': '#E3B75C #B98C48 #9A7A3C #C9A06A', 'verdigris': '#5E9C86', 'mirror': '#D9C48E', 'glass': '#8FD6E6 #9FD0DA',
    'stone': '#C9C4B8 #BDB8AC #D4CFC2 #B5AD98 #A8A08C #BFB7A2 #96907E #8E8C86 #9A978F #84827C #A8A49A #6C7FA3 #A9A49C #B4AFA6 #8E8A88 #A39E98',
    'paint': '#7E8F5A #8A9A62 #C8452F #A63A2C #2F4C7A #294470 #3A5A8A #3E4E9A #566E9C #2E3A5A',
    'coral': '#D2674A #2F7F86',
    'canvas': '#A08C50 #E2B668 #D99A4E #E8C47A #C9783E #DCD6C4', 'bone': '#D9D2BC #EADFC8 #F2EBDA #FFFFFF',
    'snow': '#EEF4F8', 'ice': '#CFE7F2 #E6F4FA #B8DAEC', 'moss': '#86A83E #A3BD4C #6F9436',
    'rope': '#C9AD78 #8C6A3C #8C7A44 #7A6A3A #B59A58', 'thatch': '#C9A961',
    'fire': '#FFB04A #7FE0A0',                                                                          # restano le celle accese dell'atlante
}
COLOUR_OF = {tuple(round(q, 4) for q in hx(h, b)): m for m, hs in _COLOURS.items() for h in hs.split() for b in (.80, .55)}
MATTER_ON, MATTER_SLOT = [False], {}
for _name in MATTERS:
    _m = bpy.data.materials.new(f"m_{_name}"); MATTER_SLOT[_name] = len(MATS); MATS.append(_m)


def matter_of(mb, r0):
    """La materia di una faccia: dal colore del pezzo, o dalla cella dell'atlante se non e' tinto. None = resta l'atlante."""
    t = getattr(mb, 't', None)
    if t is not None:
        m = COLOUR_OF.get(tuple(round(q, 4) for q in t), 'wood')
        return None if m == 'fire' else m
    u, v = r0
    inside = lambda r: r[0]-.01 <= u <= r[0]+r[2]+.01 and r[1]-.01 <= v <= r[1]+r[3]+.01
    if inside(FIRE): return None
    if any(inside(r) for r in list(S_NAT)+list(S_PAINT)): return 'rock'
    if inside(IRON): return 'iron'
    if inside(THATCH): return 'thatch'
    return 'wood'


def _box_uv(world, size):
    """Proiezione a scatola in metri; l'asse U segue il lato piu' lungo della faccia (venatura per il lungo)."""
    n = Vector()
    for i in range(len(world)): n += world[i].cross(world[(i+1) % len(world)])
    drop = max(range(3), key=lambda k: abs(n[k]))
    a, b = [k for k in range(3) if k != drop]
    if max(p[b] for p in world)-min(p[b] for p in world) > max(p[a] for p in world)-min(p[a] for p in world)+1e-4: a, b = b, a
    return [(p[a]/size, p[b]/size) for p in world]


_atlas_add = MB.add


def _matter_add(s, vs, fs, uvs, cs, mat=0, smooth=True):
    if not MATTER_ON[0] or mat != 0 or not fs: return _atlas_add(s, vs, fs, uvs, cs, mat, smooth)
    first = uvs(0, fs[0][0]) if callable(uvs) else uvs[fs[0][0]]
    name = matter_of(s, first)
    if name is None: return _atlas_add(s, vs, fs, uvs, cs, mat, smooth)
    spec = MATTERS[name]; t = getattr(s, 't', None)
    world = [s.M @ Vector(v) for v in vs]
    shade = [c if isinstance(c, tuple) else (c, c, c) for c in cs]
    if spec.get('tinted') and t: shade = [tuple(q*k for q, k in zip(c, t)) for c in shade]
    shade = [tuple(min(1., q) for q in c) for c in shade]
    faces = [dict(zip(f, _box_uv([world[i] for i in f], spec['size']))) for f in fs]
    _add(s, vs, fs, lambda fi, i: faces[fi][i], shade, MATTER_SLOT[name], smooth)


MB.add = _matter_add


def mover(name, mb, pivot, axis, kind, lo, hi, parent=None):
    MOVERS.append((name, mb, [round(v, 3) for v in pivot], axis, kind, lo, hi, parent))


def mc_round(mb, col, prof, c=(0, 0, 0), n=None, reg=None, rx=0, ry=0):
    with put(mb, c[0], c[1], c[2], 0, rx, ry): sp_round(mb, col, prof, n=n or L3(24, 14, 8), reg=reg)


def mc_disc(mb, col, r, t, c, axis='z', n=None):
    """Disco pieno (ruote dentate, perni, piatti) con l'asse scelto."""
    mc_round(mb, col, [(.001, -t/2, .7), (r*.9, -t/2, .85), (r, -t*.3, 1.0), (r, t*.3, 1.05), (r*.9, t/2, 1.1), (.001, t/2, .9)], c, n, None, 90 if axis == 'y' else 0, 90 if axis == 'x' else 0)


def mc_gear(mb, R, r, c, axis='x', col=RUSTC, teeth=12):
    mc_disc(mb, col, r*.82, .09, c, axis)
    mc_disc(mb, IRONC, r*.25, .16, c, axis, 10)
    for i in range(L3(teeth, teeth, 8)):
        a = 6.283*i/L3(teeth, teeth, 8); u, v = r*.90*math.cos(a), r*.90*math.sin(a)
        p = {'x': (c[0], c[1]+u, c[2]+v), 'y': (c[0]+u, c[1], c[2]+v), 'z': (c[0]+u, c[1]+v, c[2])}[axis]
        rot = {'x': dict(rx=a), 'y': dict(ry=-a), 'z': dict(rz=a)}[axis]
        size = {'x': (.085, r*.24, r*.17), 'y': (r*.24, .085, r*.17), 'z': (r*.24, r*.17, .085)}[axis]
        board(mb, R, p, size, col, **rot)


def mc_wheel(mb, R, r, c, axis='y', col=WOODM, spokes=12):
    """Ruota a raggi: cerchione a doghe, mozzo di ferro, cerchio di ferro."""
    def P(a, k, d=0):
        u, v = k*math.cos(a), k*math.sin(a)
        return (c[0]+d, c[1]+u, c[2]+v) if axis == 'x' else (c[0]+u, c[1]+d, c[2]+v) if axis == 'y' else (c[0]+u, c[1]+v, c[2]+d)
    m = L3(24, 16, 10)
    for i in range(m): sp_post(mb, R, P(6.283*i/m, r*.93), P(6.283*(i+1)/m, r*.93), r*.065, r*.065, col, .05)
    sp_rope(mb, [P(6.283*i/m, r) for i in range(m+1)], r*.028, IRONC)
    for i in range(L3(spokes, spokes, 6)): a = 6.283*i/L3(spokes, spokes, 6); sp_post(mb, R, P(a, r*.1), P(a, r*.9), r*.040, r*.030, col, .04)
    mc_disc(mb, col, r*.17, r*.22, c, axis, 12); mc_disc(mb, IRONC, r*.07, r*.30, c, axis, 10)


def mc_rail(mb, R, pts, h=.9, col=WOODM, rail=ROPE, step=None):
    """Parapetto: montanti ai vertici e corrente in alto e a meta'."""
    for p in pts: sp_post(mb, R, p, (p[0], p[1], p[2]+h), .045, .038, col, .06)
    for a, b in zip(pts, pts[1:]):
        sp_post(mb, R, (a[0], a[1], a[2]+h-.04), (b[0], b[1], b[2]+h-.04), .030, .030, col, .05)
        sp_rope(mb, [(a[0], a[1], a[2]+h*.5), ((a[0]+b[0])/2, (a[1]+b[1])/2, (a[2]+b[2])/2+h*.44), (b[0], b[1], b[2]+h*.5)], .016, rail)


def mc_bar(mb, R, a, b, r, col):
    sp_post(mb, R, a, b, r, r*.95, col, .03)


def marsh_stilt_dredger(R):
    """Il trampoliere da palude (tav. 222): palco su quattro zampe snodate, capanna di canne, argano e mestolo di vimini."""
    mb = MB(); H = 3.6
    for sx in (-1, 1):
        for sy in (-1, 1):
            hip = (sx*1.35, sy*1.05, H-.15); knee = (sx*2.05, sy*1.45, 1.75); foot = (sx*1.80, sy*1.55, .12)
            mc_bar(mb, R, hip, knee, .11, '#7A5C3C'); mc_bar(mb, R, knee, foot, .095, '#6A4E34')
            mc_disc(mb, IRONC, .17, .24, hip, 'x'); mc_disc(mb, IRONC, .15, .22, knee, 'x'); wrap(mb, foot[0], foot[1], .42, .13, 4)
            mc_round(mb, '#5A4630', [(.001, -.10, .6), (.42, -.08, .7), (.36, .06, 1.0), (.16, .18, 1.1), (.001, .20, .9)], (foot[0], foot[1], .06))
            mc_bar(mb, R, (sx*1.62, sy*1.22, 2.75), (sx*.5, sy*1.05, H-.12), .05, '#6A4E34')
        mc_bar(mb, R, (sx*2.05, -1.45, 1.75), (sx*2.05, 1.45, 1.75), .05, '#6A4E34')
    for i in range(16): board(mb, R, (-1.80+i*.24, 0, H), (.228, 2.70+R.uniform(-.05, .05), .09), R.choice(('#8A6A46', '#7E603E', '#96744E')))
    for y in (-1.15, 1.15): mc_bar(mb, R, (-1.95, y, H-.14), (1.95, y, H-.14), .10, '#5E4830')
    mc_rail(mb, R, [(-.45, -1.30, H+.05), (-1.82, -1.30, H+.05), (-1.82, 1.30, H+.05), (0, 1.30, H+.05), (1.82, 1.30, H+.05), (1.82, -1.30, H+.05), (.45, -1.30, H+.05)])
    cx, cy = .45, .35                                                                                   # la capanna
    for sx in (-1, 1):
        for sy in (-1, 1): mc_bar(mb, R, (cx+sx*.95, cy+sy*.75, H), (cx+sx*.95, cy+sy*.75, H+1.6), .065, '#5E4830')
    for i in range(11):
        x = cx-.90+i*.18
        for y in (cy+.75, cy-.75):
            if not (y < cy and 2 <= i <= 4): board(mb, R, (x, y, H+.78), (.17, .05, 1.45+R.uniform(-.04, .03)), R.choice(('#7E8F5A', '#8A9A62', '#A08C50')))
    for i in range(9):
        y = cy-.70+i*.175
        for x in (cx-.95, cx+.95): board(mb, R, (x, y, H+.78), (.05, .165, 1.45+R.uniform(-.04, .03)), R.choice(('#7E8F5A', '#8A9A62', '#A08C50')))
    board(mb, R, (cx+.35, cy-.79, H+1.0), (.52, .04, .42), '#3A2A1C')
    for k in range(3): board(mb, R, (cx+.35-.17+k*.17, cy-.81, H+1.0), (.03, .03, .42), '#C9A06A')
    board(mb, R, (cx+.35, cy-1.0, H+1.33), (.75, .45, .035), '#7E8F5A', rx=.42)
    for k in range(5):                                                                                  # tetto di canne a gradoni
        t = k/5; mc_round(mb, THATCHC, [(1.50*(1-t), 0, .72), (1.50*(1-t)*.99, .10, 1.0), (1.50*(1-t-.18)+.02, .30, 1.12)], (cx, cy, H+1.52+k*.19), L3(22, 14, 8), THATCH)
    mc_bar(mb, R, (cx, cy, H+2.4), (cx, cy, H+2.9), .04, '#5E4830')
    for k in range(L3(9, 7, 0)): mc_bar(mb, R, (-.30, -1.45, .55+k*.36), (.30, -1.45, .55+k*.36), .030, '#B59A58')
    for sx in (-.30, .30): sp_rope(mb, [(sx, -1.33, H+.95), (sx, -1.45, H), (sx*1.04, -1.45, .35)], .022)
    mc_gear(mb, R, .36, (1.90, -.55, H+.55), 'x'); mc_gear(mb, R, .22, (1.90, -.05, H+.42), 'x')
    for y in (-.85, .25): board(mb, R, (1.78, y, H+.40), (.12, .10, .80), '#5E4830')
    for k in range(L3(14, 10, 6)): a = R.uniform(0, 6.28); rock(mb, R, R.uniform(.5, 2.6)*math.cos(a), R.uniform(.4, 2.0)*math.sin(a), -.12, .3, .26, .16, 3)
    ring_reeds(mb, R, 2.5, 2.0, 12, .9)
    cr = MB()                                                                                           # manovella
    mc_bar(cr, R, (-.10, 0, 0), (.30, 0, 0), .045, IRONC); mc_bar(cr, R, (.30, 0, 0), (.30, 0, -.34), .035, IRONC); mc_bar(cr, R, (.30, 0, -.34), (.55, 0, -.34), .045, '#C9A06A')
    mc_disc(cr, '#8A6A46', .16, .34, (.05, 0, 0), 'x')
    mover('crank', cr, (1.95, -.55, H+.55), 'x', 'rot', 0, 360)
    ar = MB()                                                                                           # braccio col mestolo, perno sul bordo del palco
    for sx in (-.42, .42): mc_bar(ar, R, (sx, 0, 0), (sx*.6, -1.55, .55), .07, '#8A6A46'); mc_disc(ar, IRONC, .10, .12, (sx, 0, 0), 'x')
    mc_bar(ar, R, (-.26, -1.55, .55), (.26, -1.55, .55), .05, IRONC); sp_rope(ar, [(0, -1.55, .55), (0, -1.56, -1.60)], .025)
    for k in range(3): a = 6.283*k/3; sp_rope(ar, [(0, -1.56, -1.60), (.48*math.cos(a), -1.56+.48*math.sin(a), -2.15)], .016)
    mc_round(ar, '#8C7A44', [(.001, -.62, .5), (.24, -.55, .7), (.45, -.34, .95), (.52, 0, 1.1), (.47, .02, .6), (.38, -.28, .4), (.001, -.45, .35)], (0, -1.56, -2.15), L3(20, 12, 8), WICK)
    for z, r in ((-.02, .52), (-.30, .46), (-.52, .30)): ring_cord(ar, 0, -1.56, -2.15+z, r, .028, '#7A6A3A')
    mover('boom', ar, (0, -1.35, H+.35), 'x', 'rot', -28, 22)
    return mb, [((-1.9, -1.35, H-.2), (1.9, 1.35, H+.05)), ((-2.2, -1.75, -.05), (-1.6, -1.25, 1.8)), ((1.6, -1.75, -.05), (2.2, -1.25, 1.8)), ((-2.2, 1.25, -.05), (-1.6, 1.75, 1.8)), ((1.6, 1.25, -.05), (2.2, 1.75, 1.8)), ((cx-1.0, cy-.8, H), (cx+1.0, cy+.8, H+1.6))]


def forest_listening_horn(R):
    """L'orecchio di cedro (tav. 222): tromba di doghe su una piattaforma girevole costruita sul ceppo."""
    mb = MB(); D = 1.25
    with tint(mb, '#6E3E28'): limb(mb, R, [(0, 0, -.3), (0, 0, .5), (0, 0, D-.12)], lambda t: lerp(1.75, 1.35, min(1, t*1.8)), '#6E3E28', L3(30, 18, 10), .12, .24, .2, 9)
    for k in range(9):
        a = 6.283*k/9+.2
        with tint(mb, '#5E3524'): limb(mb, R, [(1.3*math.cos(a), 1.3*math.sin(a), .5), (2.1*math.cos(a), 2.1*math.sin(a), .08), (2.9*math.cos(a+.1), 2.9*math.sin(a+.1), -.12)], lambda t: lerp(.30, .05, t), '#5E3524', 9, .15, .2, .3, 3)
    n = 14
    for i in range(n):
        a = 6.283*i/n
        board(mb, R, (2.0*math.cos(a), 2.0*math.sin(a), D), (1.30, .86, .09), ('#8E4A30', '#7E4029', '#9A5436')[i % 3], rz=a)
        mc_bar(mb, R, (2.45*math.cos(a), 2.45*math.sin(a), -.1), (2.45*math.cos(a), 2.45*math.sin(a), D-.05), .08, '#5E3524')
    mc_rail(mb, R, [(2.6*math.cos(a), 2.6*math.sin(a), D+.04) for a in (6.283*(i+.5)/n-1.571 for i in range(n))], .85, '#6E3E28')
    for k in range(6): board(mb, R, (0, -2.75-k*.30, D-.16-k*.20), (1.15, .32, .07), '#8E4A30')
    for sx in (-.62, .62): mc_bar(mb, R, (sx, -2.6, D-.1), (sx, -4.45, -.05), .08, '#5E3524')
    for k in range(L3(22, 14, 6)): a = R.uniform(0, 6.28); rock(mb, R, R.uniform(1.5, 2.6)*math.cos(a), R.uniform(1.5, 2.6)*math.sin(a), -.08, .34, .3, .2, 3)
    tt = MB()                                                                                           # piano girevole, forcella e tromba
    mc_round(tt, '#7E4029', [(.001, -.02, .6), (1.45, -.02, .8), (1.48, .10, 1.05), (1.36, .14, 1.1), (.001, .14, .95)], (0, 0, 0), L3(32, 20, 10), WOODS[2])
    ring_cord(tt, 0, 0, .09, 1.50, .045, IRONC)
    for sx in (-1, 1):
        mc_bar(tt, R, (sx*1.05, .35, .1), (sx*.95, .25, 1.95), .11, '#5E3524'); mc_bar(tt, R, (sx*1.05, -.55, .1), (sx*.95, .2, 1.6), .08, '#5E3524')
        mc_disc(tt, IRONC, .22, .26, (sx*.95, .25, 1.9), 'x')
    mc_round(tt, '#8A5A36', [(.001, .9, .6), (.34, .92, .8), (.34, 1.20, 1.0), (.22, 1.3, 1.05), (.001, 1.3, .9)], (0, 0, .42), L3(16, 10, 7), None, -76)
    with put(tt, 0, .25, 1.90, 0, 104):                                                                 # asse della tromba: verso -Y, appena in su
        outer = [(.24, -.95, .7), (.34, -.35, .85), (.55, .30, .95), (.92, .95, 1.0), (1.48, 1.55, 1.05), (2.15, 1.95, 1.12), (2.28, 2.02, 1.2)]
        sp_round(tt, '#9A4A2C', outer, n=L3(28, 18, 10), reg=WOODS[3])
        sp_round(tt, '#A0502E', [(2.22, 2.04, .9), (1.45, 1.63, .75), (.90, 1.05, .6), (.52, .40, .45), (.20, -.30, .3), (.001, -.35, .2)], n=L3(28, 18, 10), reg=WOODS[3])
        for r, z in ((.56, .30), (.93, .95), (1.49, 1.55), (2.26, 2.01)): ring_cord(tt, 0, 0, z, r, .045, '#C9A06A')
        for i in range(L3(14, 14, 7)):
            a = 6.283*i/L3(14, 14, 7); sp_rope(tt, [(rr*1.015*math.cos(a), rr*1.015*math.sin(a), z) for rr, z, _ in outer], .022, '#4A2A1A')
        with tint(tt, '#6A3A24'): [log(tt, R, (.26*math.cos(a), .26*math.sin(a), -.9), (.14*math.cos(a), .14*math.sin(a), -1.3), .05, wob=.03) for a in (0, 1.57, 3.14, 4.71)]
    for x, y in ((0, 1.65),):
        stool(tt, R, x, y-.45, .5, .2)
    mover('turntable', tt, (0, 0, D+.02), 'z', 'rot', -180, 180)
    wh = MB(); mc_wheel(wh, R, .55, (0, 0, 0), 'y', '#7E4029', 8)
    for i in range(8): a = 6.283*i/8; mc_bar(wh, R, (.55*math.cos(a), 0, .55*math.sin(a)), (.72*math.cos(a), 0, .72*math.sin(a)), .030, '#C9A06A')
    mover('wheel', wh, (1.55, -1.75, D+.85), 'y', 'rot', 0, 360)
    for y in (-1.62, -1.88): mc_bar(mb, R, (1.55, y, D), (1.55, y, D+.9), .06, '#5E3524')
    return mb, [((-2.55, -2.55, -.05), (2.55, 2.55, D+.05)), ((-.6, -4.45, -.05), (.6, -2.55, D), 0.0, D)]


def field_wind_wagon(R):
    """Il carro a vela (tav. 222): scafo su quattro ruote alte, vela rattoppata, timone e ancora."""
    mb = MB(); Z = 1.05
    sp_hull(mb, 6.6, 1.25, 1.15, '#B38A58', 0, 0, Z)
    for i in range(15):
        x = -2.55+i*.36; w = 2*1.25*(1-abs(x/3.3)**2.2)*.94
        board(mb, R, (x, 0, Z+.62), (.34, w, .07), R.choice(('#C9A877', '#B9975F', '#BFA06C')))
    for sg in (-1, 1):
        sp_rope(mb, [(x, sg*1.29*(1-abs(x/3.3)**2.2), Z+.62+.63*abs(x/3.3)**3) for x in (-3.2+i*.4 for i in range(17))], .055, '#B5683A')
        mc_rail(mb, R, [(x, sg*1.15*(1-abs(x/3.3)**2.2), Z+.90+.5*abs(x/3.3)**3) for x in (-2.7, -1.8, -.9, 0, .9, 1.8, 2.7)], .45, '#8A6A46')
    for sx in (-2.0, 2.0):
        mc_bar(mb, R, (sx, -1.55, .95), (sx, 1.55, .95), .09, '#6A4E34'); board(mb, R, (sx, 0, 1.15), (.30, 1.5, .30), '#8A6A46')
    for sx in (-1.95, -.65):                                                                            # cabina a poppa (-X)
        for sy in (-.72, .72): mc_bar(mb, R, (sx, sy, Z+.62), (sx, sy, Z+1.85), .055, '#6A4E34')
    for i in range(8):
        x = -1.90+i*.175; board(mb, R, (x, .74, Z+1.22), (.165, .05, 1.15), R.choice(('#B9975F', '#A88A58')))
    for i in range(7): board(mb, R, (-1.98, -.60+i*.2, Z+1.22), (.05, .19, 1.15), R.choice(('#B9975F', '#A88A58')))
    for sg in (-1, 1): board(mb, R, (-1.30, sg*.43, Z+2.06), (1.65, .98, .06), THATCHC, rx=-sg*.42)
    for k in range(3): sp_rope(mb, [(-2.10+k*.78, -.88, Z+1.86), (-2.10+k*.78, 0, Z+2.28), (-2.10+k*.78, .88, Z+1.86)], .03)
    board(mb, R, (-1.3, .40, Z+.95), (1.0, .42, .08), '#8A6A46')
    mc_bar(mb, R, (.55, 0, Z+.3), (.55, 0, Z+5.2), .14, '#7A5C3C'); wrap(mb, .55, 0, Z+1.2, .16, 6)
    for x, y in ((3.2, 0), (-2.9, 0), (.2, -1.1), (.2, 1.1)): sp_rope(mb, [(.55, 0, Z+5.1), (x, y, Z+1.0)], .016)
    sp_round(mb, IRONC, [(.001, 0, .6), (.16, .02, .9), (.17, .09, 1.0), (.001, .12, .8)], c=(1.6, -.55, Z+.66))
    for k in range(4): ring_cord(mb, 1.6, -.55, Z+.80+k*.03, .22-.03*k, .03)
    mc_bar(mb, R, (3.15, -.6, Z+.9), (3.55, -.95, .25), .045, IRONC)
    for a in (-1, 1): sp_rope(mb, [(3.55, -.95, .25), (3.55+a*.28, -.95, .16), (3.55+a*.36, -.95, .38)], .045, IRONC)
    sail = MB()
    for z, L in ((3.9, 1.85), (1.35, 2.05)): mc_bar(sail, R, (0, -L, z), (0, L, z), .06, '#6A4E34')
    for k, col in enumerate(('#E2B668', '#D99A4E', '#E8C47A', '#C9783E', '#E2B668')):
        y0, y1 = -1.90+k*.76, -1.90+(k+1)*.76
        f = lambda u, v: Vector((.55*math.sin(math.pi*v)*(1-((lerp(y0, y1, u))/2.3)**2)+.02, lerp(y0, y1, u)*lerp(1.04, .93, v), lerp(1.40, 3.86, v)))
        with tint(sail, col): sheet(sail, f, 4, L3(10, 6, 3), CLEAN); sheet(sail, f, 4, L3(10, 6, 3), CLEAN, flip=True)
        sp_rope(sail, [f(0, v/6) for v in range(7)], .012, '#7A4A2A')
    mover('sail', sail, (.62, 0, Z), 'z', 'rot', -40, 40)
    for i, (sx, sy) in enumerate(((-2.0, -1.62), (2.0, -1.62), (-2.0, 1.62), (2.0, 1.62))):
        wh = MB(); mc_wheel(wh, R, .95, (0, 0, 0), 'y', '#8A6A46'); mover(f'wheel{i+1}', wh, (sx, sy, .95), 'y', 'rot', 0, 360)
    ti = MB(); mc_bar(ti, R, (0, 0, 0), (0, 0, .85), .07, '#6A4E34'); mc_bar(ti, R, (0, 0, .85), (1.05, 0, 1.0), .05, '#8A6A46'); mc_bar(ti, R, (0, 0, -.55), (-.30, 0, -.60), .09, '#6A4E34')
    mover('tiller', ti, (-2.75, 0, Z+.75), 'z', 'rot', -35, 35)
    return mb, [((-3.0, -1.2, Z-.1), (3.0, 1.2, Z+.66)), ((-2.0, -.75, Z+.66), (-.65, .75, Z+2.1))]


def mountain_tip_bridge(R):
    """Il ponte a bilico (tav. 222): campata di 9 m su un pilone di ardesia, contrappeso a cesta e leva col nottolino."""
    mb = MB(); D = 2.4
    for sy in (-1.25, 1.25):
        for k, (w, z) in enumerate(((1.25, 0), (1.05, .55), (.90, 1.10), (.80, 1.65), (.68, 2.15))):
            for j in range(2): rock(mb, R, R.uniform(-.06, .06)+(j-.5)*w*.45, sy, z-.1, w*.62, .66, .66, 0)
        mc_disc(mb, BRONZE, .30, .42, (0, sy, D), 'y'); mc_disc(mb, IRONC, .11, .55, (0, sy, D), 'y')
    mc_bar(mb, R, (0, -1.25, 1.1), (0, 1.25, 1.1), .16, SLATE)
    for sx in (-4.9, 4.9):                                                                              # spalle d'appoggio
        for y in (-.9, -.3, .3, .9):
            for z in (0, .6, 1.2): rock(mb, R, sx+R.uniform(-.1, .1), y, z-.15, .85, .68, .72, 3 if z > 1 else 0)
        board(mb, R, (sx, 0, D-.19), (1.15, 2.2, .20), SLATE)
    tufts(mb, R, [(-5.3, -1.3), (5.3, 1.2), (-4.6, 1.4), (4.8, -1.4), (.9, -1.7), (-.9, 1.7)], .7)
    br = MB()
    for i in range(30): board(br, R, (-4.35+i*.30, 0, -.02), (.285, 1.75+R.uniform(-.03, .03), .09), R.choice(('#8A6444', '#7A583C', '#96704C')))
    for sy in (-.80, .80):
        mc_bar(br, R, (-4.5, sy, -.16), (4.5, sy, -.16), .13, '#5E4430')
        for x0 in (-3.9, -2.3, 1.1, 2.7):
            for k in range(4): mc_bar(br, R, (x0+k*.40, sy, .02), (x0+k*.40, sy, .78), .042, VERMIL)
            mc_bar(br, R, (x0-.12, sy, .80), (x0+1.32, sy, .80), .052, VERMIL); mc_bar(br, R, (x0-.05, sy, .45), (x0+1.25, sy, .45), .030, VERMIL)
    mc_bar(br, R, (0, -1.25, -.02), (0, 1.25, -.02), .14, BRONZE)
    for sy in (-.95, .95): mc_bar(br, R, (-4.55, sy, -.1), (-4.55, sy, 1.75), .085, '#5E4430')
    mc_bar(br, R, (-4.55, -1.05, 1.72), (-4.55, 1.05, 1.72), .085, '#5E4430')
    mc_round(br, '#8C6A3C', [(.001, -.95, .5), (.62, -.92, .7), (.86, -.50, .95), (.95, .15, 1.08), (1.0, .28, 1.15), (.90, .28, .6), (.001, .10, .4)], (-4.9, 0, .45), L3(24, 14, 9), WICK)
    for z, r in ((-.45, .87), (-.05, .93), (.30, 1.0)): ring_cord(br, -4.9, 0, .45+z, r, .045, '#6A4E2C')
    for k in range(L3(11, 8, 4)): a = 6.283*k/8; rock(br, R, -4.9+(.55 if k < 8 else .15)*math.cos(a), (.55 if k < 8 else .15)*math.sin(a), .55+(0 if k < 8 else .22), .5, .46, .4, 0)
    for sy in (-.9, .9): sp_rope(br, [(-4.55, sy, 1.72), (-4.95, sy*.8, .85)], .035)
    mover('span', br, (0, 0, D), 'y', 'rot', -20, 0)
    for y in (-1.38, -1.72): board(mb, R, (4.9, y, D+.02), (.45, .10, .45), BRONZE)
    lv = MB(); mc_bar(lv, R, (0, 0, 0), (-.20, 0, 1.05), .045, IRONC); sp_round(lv, VERMIL, [(.001, -.02, .7), (.09, .03, 1.0), (.09, .12, 1.1), (.001, .18, 1.2)], c=(-.21, 0, 1.03)); mc_disc(lv, BRONZE, .16, .26, (0, 0, 0), 'y')
    mover('lever', lv, (4.9, -1.55, D+.20), 'y', 'rot', 0, 45)
    return mb, [((-5.4, -1.1, -.05), (-4.45, 1.1, D-.09)), ((4.45, -1.1, -.05), (5.4, 1.1, D-.09)), ((-.7, -1.6, -.05), (.7, -.95, D)), ((-.7, .95, -.05), (.7, 1.6, D))]


def coast_moon_mirror(R):
    """Lo specchio per richiamare la luna (tav. 223): disco di bronzo in due anelli, girato da un argano."""
    mb = MB()
    for r, z0, z1 in ((2.35, -.2, .30), (1.85, .30, .62), (1.35, .62, .92)):
        mc_round(mb, '#B5AD98', [(r, z0, .6), (r, z1-.07, .95), (r-.07, z1, 1.1), (.001, z1, 1.0)], (0, 0, 0), L3(28, 18, 10), PLASTER)
        for i in range(L3(int(r*9), int(r*7), 8)):
            a = 6.283*i/int(r*9); sp_round(mb, R.choice(('#A8A08C', '#BFB7A2', '#96907E')), [(.001, 0, .8), (.20, .02, 1.0), (.17, .20, 1.15), (.001, .23, 1.0)], c=(r*math.cos(a), r*math.sin(a), max(0, z0)+.03), n=6)
    for k in range(L3(18, 12, 6)): a = R.uniform(0, 6.28); rock(mb, R, R.uniform(2.3, 2.8)*math.cos(a), R.uniform(2.3, 2.8)*math.sin(a), -.12, .45, .4, .28, 0)
    cap = MB()                                                                                          # argano a quattro stanghe
    mc_round(cap, '#8C7B65', [(.95, 0, .7), (1.08, .10, 1.0), (.92, .22, 1.1), (.001, .24, .9)], (0, 0, 0), L3(24, 14, 9), WOODS[1])
    for i in range(4):
        a = 6.283*i/4+.785; mc_bar(cap, R, (.9*math.cos(a), .9*math.sin(a), .12), (2.75*math.cos(a), 2.75*math.sin(a), .12), .085, '#8C7B65')
        sp_round(cap, BRONZEG, [(.001, -.11, .7), (.11, -.07, 1.0), (.11, .07, 1.1), (.001, .11, .9)], c=(2.75*math.cos(a), 2.75*math.sin(a), .12))
    ring_cord(cap, 0, 0, .12, 1.10, .05, IRONC)
    mover('capstan', cap, (0, 0, .93), 'z', 'rot', 0, 360)
    tu = MB()                                                                                           # torretta: gira con l'argano e porta gli anelli
    mc_round(tu, BRONZE, [(.55, .0, .7), (.62, .14, 1.05), (.34, .40, .95), (.26, .75, 1.1), (.001, .76, .9)], (0, 0, 0))
    for sx, col in ((-1, CORAL), (1, TEAL)):
        path = [(sx*.35, 0, .35), (sx*1.25, .0, .62), (sx*1.95, 0, 1.35), (sx*2.10, 0, 2.35)]
        with tint(tu, col): limb(tu, R, path, lambda t: lerp(.20, .12, t), col, L3(12, 8, 6), .14, .12, .4, 5)
        for z0, x0, dx, dz in ((.80, 1.45, .55, .10), (1.35, 1.93, .42, .35), (1.90, 2.05, .36, .40), (.60, 1.0, .10, .55)):
            with tint(tu, col): limb(tu, R, [(sx*x0, 0, z0), (sx*(x0+dx*.7), R.uniform(-.15, .15), z0+dz*.6), (sx*(x0+dx), R.uniform(-.2, .2), z0+dz*1.3)], lambda t: lerp(.085, .03, t), col, 7, .1, .08, 0, 4)
        mc_disc(tu, BRONZEG, .26, .34, (sx*2.05, 0, 2.55), 'x'); wrap(tu, sx*2.08, 0, 2.20, .18, 5)
    m = L3(48, 30, 16)
    for r, col in ((1.92, BRONZEG), (1.82, BRONZE)):
        sp_rope(tu, [(r*math.sin(a), 0, 2.55-r*math.cos(a)) for a in (-2.45+4.9*i/m for i in range(m+1))], .070 if r > 1.85 else .030, col)
    mc_bar(tu, R, (0, 0, .7), (0, 0, .80), .2, BRONZE)
    mover('turret', tu, (0, 0, 1.15), 'z', 'rot', -180, 180, 'capstan')
    di = MB()
    mc_round(di, '#D9C48E', [(.001, .0, 1.25), (.55, .03, 1.18), (1.10, .14, 1.05), (1.52, .30, .95), (1.62, .34, 1.1)], (0, 0, 0), L3(40, 24, 12), None, 90)
    mc_round(di, BRONZEG, [(1.62, .34, .9), (1.66, .24, 1.0), (1.40, .02, .8), (.70, -.16, .7), (.001, -.22, .6)], (0, 0, 0), L3(40, 24, 12), None, 90)
    for r, y in ((1.63, -.34), (1.12, -.155), (.55, -.04)):
        sp_rope(di, [(r*math.cos(a), y, r*math.sin(a)) for a in (6.283*i/m for i in range(m+1))], .045 if r > 1.5 else .018, BRONZE)
    for i in range(8): a = 6.283*i/8; sp_rope(di, [(r*math.cos(a), -y-.012, r*math.sin(a)) for r, y in ((.25, .01), (.55, .032), (1.10, .14), (1.55, .305))], .012, '#9A7A3C')
    mc_bar(di, R, (0, 0, 0), (0, -.55, 0), .05, BRONZE)
    for i in range(8): a = 6.283*i/8; mc_bar(di, R, (0, -.52, 0), (.28*math.cos(a), -.52, .28*math.sin(a)), .030, BRONZE)
    for sx in (-1, 1): mc_bar(di, R, (sx*1.63, -.20, 0), (sx*2.0, 0, 0), .06, IRONC)
    mover('dish', di, (0, 0, 3.70), 'x', 'rot', -35, 25, 'turret')
    return mb, [((-2.35, -2.35, -.05), (2.35, 2.35, .30)), ((-1.85, -1.85, .30), (1.85, 1.85, .62)), ((-1.35, -1.35, .62), (1.35, 1.35, .92))]


def floe_sledge_house(R):
    """La casa-slitta (tav. 223): capanna di pelli su due lunghi pattini di legno di deriva."""
    mb = MB(); Z = .78
    for sy in (-1.25, 1.25):
        path = [(-3.0, sy, .55), (-2.6, sy, .14), (-1.0, sy, .10), (1.6, sy, .10), (2.8, sy, .20), (3.45, sy, .75), (3.55, sy, 1.45), (3.20, sy, 1.72), (2.98, sy, 1.50), (3.12, sy, 1.36)]
        with tint(mb, BONEC): limb(mb, R, path, lambda t: lerp(.16, .09, t**2), BONEC, L3(14, 9, 6), .08, .14, .5, 7)
        sp_rope(mb, [(x, sy, .015) for x in (-2.5, -1, .5, 2, 2.7)], .035, IRONC)
        for x in (-2.2, -.75, .75, 2.1): mc_bar(mb, R, (x, sy, .16), (x, sy*.94, Z-.05), .085, '#B9AE9A'); wrap(mb, x, sy, .22, .15, 4)
        sp_rope(mb, sag((3.45, sy, .8), (4.5, sy*.35, .06), .18), .03)
    for x in (-2.2, -.75, .75, 2.1): mc_bar(mb, R, (x, -1.28, Z-.06), (x, 1.28, Z-.06), .09, '#A89C86')
    for i in range(14): board(mb, R, (-2.45+i*.36, 0, Z+.05), (.34, 2.55, .09), R.choice(('#A89C86', '#B9AE9A', '#968A74')))
    X0, X1, W, E, T = -2.0, 1.55, 1.05, Z+1.45, Z+2.35
    for i in range(17):
        x = X0+i*(X1-X0)/16
        for sy in (-W, W):
            if not (sy < 0 and abs(x+.9) < .46) and not (sy < 0 and abs(x-.75) < .50): board(mb, R, (x, sy, Z+.78), (.22, .08, 1.42), R.choice((FNIGHT, '#3A5A8A', '#294470')))
    for x, w_ in ((-.9, .46), (.75, .50)):
        board(mb, R, (x, -W, Z+1.38), (w_*2+.1, .08, .22), FNIGHT)
    board(mb, R, (.75, -W, Z+.35), (1.0, .08, .56), FNIGHT)
    for x in (X0, X1):
        for i in range(10):
            y = -W+.105+i*.21; h = 1.42+.82*math.cos(y/W*1.45); board(mb, R, (x, y, Z+.08+h/2), (.08, .205, h), R.choice((FNIGHT, '#3A5A8A')))
    mc_round(mb, '#FFB04A', [(.001, 0, 1.0), (.36, .0, 1.1), (.36, .03, 1.0)], (.75, -W+.01, Z+.95), 16, FIRE, 90)
    m = L3(26, 16, 10)
    for r, col in ((.40, BONEC), (.20, BONEC)): sp_rope(mb, [(.75+r*math.cos(a), -W-.05, Z+.95+r*math.sin(a)) for a in (6.283*i/m for i in range(m+1))], .045 if r > .3 else .02, col)
    for a in (0, 1.571): mc_bar(mb, R, (.75-.38*math.cos(a), -W-.05, Z+.95-.38*math.sin(a)), (.75+.38*math.cos(a), -W-.05, Z+.95+.38*math.sin(a)), .025, BONEC)
    roof = lambda u, v: Vector((lerp(X0-.45, X1+.45, u), -math.cos(math.pi*v)*(W+.38), E-.12+(T-E+.20)*math.sin(math.pi*v)**.72-.05*math.sin(u*math.pi*5)**2*math.sin(math.pi*v)))
    with tint(mb, HIDEW): sheet(mb, roof, L3(20, 12, 6), L3(16, 10, 6), CLEAN); sheet(mb, lambda u, v: roof(u, v)-Vector((0, 0, .07)), L3(20, 12, 6), L3(16, 10, 6), CLEAN, flip=True)
    for k in range(6):
        u = k/5; rib = [roof(u, v/14)+Vector((0, 0, .035)) for v in range(15)]
        sp_rope(mb, rib, .055, BONEC)
        if k < 5 and C.lod < 2:
            for j in range(1, 12): p = roof(u+.1, j/12)+Vector((0, 0, .03)); sp_rope(mb, [p+Vector((-.06, 0, 0)), p+Vector((.06, .02, 0))], .008, '#6A5844')
    sp_rope(mb, [roof(u/10, .5)+Vector((0, 0, .08)) for u in range(11)], .14, SNOWC)
    for u in (0, 1):
        for v in (.04, .96): sp_rope(mb, [roof(u, v), roof(.5, v)], .07, SNOWC)
    for k in range(L3(34, 18, 6)):
        u, sd = R.random(), R.choice((.012, .988)); p = roof(u, sd); l = R.uniform(.10, .34)
        with tint(mb, '#CFE7F2'): log(mb, R, p+Vector((0, 0, -.02)), p+Vector((0, 0, -l)), .030, .004, wob=.04)
    mc_round(mb, IRONC, [(.13, 0, .8), (.13, .75, 1.0), (.19, .80, 1.1), (.16, .92, .9), (.001, .93, .7)], (-1.35, .3, T-.10), 12, IRON)
    sp_round(mb, SNOWC, [(.001, 0, .9), (.17, .01, 1.05), (.001, .09, 1.15)], c=(-1.35, .3, T+.82))
    board(mb, R, (.75, -W-.30, Z+.42), (1.25, .46, .08), '#B9AE9A')
    for x in (.25, 1.25): mc_bar(mb, R, (x, -W-.45, Z+.08), (x, -W-.42, Z+.40), .045, '#968A74')
    with tint(mb, '#3E4E9A'): sheet(mb, lambda u, v: Vector((.35+.55*u, -W-.56+.46*v, Z+.475-(.24*(1-v*4) if v < .25 else 0))), 4, 8, CLEAN)
    mc_bar(mb, R, (X0-.55, .45, Z+.2), (X0-.55, .45, Z+1.9), .05, IRONC)
    for a in (-1, 1): sp_rope(mb, [(X0-.55, .45, Z+1.9), (X0-.55+a*.25, .45, Z+1.95), (X0-.55+a*.32, .45, Z+1.66)], .05, IRONC)
    sp_rope(mb, sag((X0-.55, .45, Z+1.7), (X0, .45, Z+.9), .15), .03, IRONC)
    for k in range(L3(16, 10, 4)): a = 6.283*k/16; sp_round(mb, SNOWC, [(.001, -.06, .9), (.36, -.02, 1.0), (.22, .08, 1.12), (.001, .11, 1.18)], c=(3.3*math.cos(a), 1.75*math.sin(a), 0), n=8)
    dr = MB()
    for i in range(4): board(dr, R, (.10+i*.19, 0, .62), (.18, .07, 1.22+.10*math.sin(math.pi*(i+.5)/4)), '#968A74')
    for z in (.22, .95): board(dr, R, (.39, -.045, z), (.76, .02, .06), IRONC)
    mc_disc(dr, BRONZE, .045, .10, (.66, -.06, .60), 'y')
    mover('door', dr, (-1.29, -W-.02, Z+.10), 'z', 'rot', -100, 0)
    return mb, [((-2.55, -1.3, -.05), (2.55, 1.3, Z+.10)), ((X0, -W, Z+.1), (X1, W, T))]


def hold_correcting_engine(R):
    """La macchina che cancella (tav. 223): carrello su rotaie con un pennello gigante e una lente."""
    mb = MB()
    for sy in (-.75, .75):
        mc_bar(mb, R, (-4.0, sy, .09), (4.0, sy, .09), .055, IRONC); mc_bar(mb, R, (-4.0, sy, .03), (4.0, sy, .03), .075, '#2E2E36')
    for i in range(17): board(mb, R, (-4.0+i*.5, 0, 0), (.22, 2.0, .07), '#4A3628')
    ca = MB()
    board(ca, R, (0, 0, .55), (2.5, 1.35, .26), '#5A5E6A')
    for sx in (-1.22, 1.22): board(ca, R, (sx, 0, .55), (.14, 1.50, .34), BRONZE)
    for i in range(L3(12, 8, 0)):
        x = -1.1+i*.2
        for sy in (-.69, .69): mc_disc(ca, BRASSC, .035, .06, (x, sy, .55), 'y', 8)
    for sx in (-.28, .28):
        for sy in (-.28, .28): mc_bar(ca, R, (-.55+sx, sy, .68), (-.55+sx*.8, sy*.8, 3.5), .065, '#4A4E5C')
    for k in range(7):
        z = .9+k*.38; s = .28-.008*k
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            mc_bar(ca, R, (-.55+a[0]*s, a[1]*s, z), (-.55+b[0]*s, b[1]*s, z), .030, '#4A4E5C')
            mc_bar(ca, R, (-.55+a[0]*s, a[1]*s, z), (-.55+b[0]*s, b[1]*s, z+.36), .018, IRONC)
    board(ca, R, (-.55, 0, 3.55), (.80, .80, .16), BRONZE)
    for x, y, z, r in ((-.55, -.34, 1.25, .34), (-.20, -.34, 1.72, .22), (-.90, -.34, 1.85, .18), (.20, -.70, .95, .25), (-.62, -.34, 2.55, .24)):
        mc_gear(ca, R, r, (x, y, z), 'y', BRASSC if r < .3 else RUSTC)
    for x, z in ((-.55, 3.78), (-.85, 3.05), (-.25, 3.05)):
        mc_disc(ca, BRASSC, .14, .09, (x, -.34, z), 'y'); mc_disc(ca, '#F2EBDA', .105, .10, (x, -.345, z), 'y'); sp_rope(ca, [(x, -.41, z), (x+.06, -.41, z+.06)], .008, '#1A1A22')
    for sy in (-.22, .22): sp_rope(ca, [(-.9, sy, .7), (-1.0, sy*1.6, 1.8), (-.85, sy, 2.9), (-.6, sy, 3.5)], .045, BRONZE)
    board(ca, R, (.75, .12, .92), (.62, .60, .12), INKBLUE); board(ca, R, (1.06, .12, 1.36), (.12, .60, .82), INKBLUE, ry=.12)
    mc_bar(ca, R, (.75, .12, .66), (.75, .12, .90), .08, IRONC)
    for k, (x, y) in enumerate(((.42, -.25), (.62, -.30), (.82, -.28), (.40, .50))):
        mc_bar(ca, R, (x, y, .68), (x-.12, y, 1.35+.08*k), .022, IRONC); sp_round(ca, VERMIL, [(.001, 0, .8), (.055, .03, 1.1), (.001, .09, 1.2)], c=(x-.12, y, 1.33+.08*k))
    board(ca, R, (.15, -.62, .98), (.55, .14, .42), '#4A4E5C'); mc_disc(ca, REDCORD, .10, .05, (.15, -.70, 1.0), 'y')
    for dx in (-.04, .04): board(ca, R, (.15+dx, -.72, .80), (.05, .015, .30), REDCORD, ry=dx*3)
    mover('carriage', ca, (0, 0, .08), 'x', 'slide', -2.6, 2.6)
    for i, (sx, sy) in enumerate(((-.8, -.75), (.8, -.75), (-.8, .75), (.8, .75))):
        wh = MB(); mc_wheel(wh, R, .32, (0, 0, 0), 'y', '#5A5E6A', 8); mover(f'wheel{i+1}', wh, (sx, sy, .39), 'y', 'rot', 0, 360, 'carriage')
    br = MB()                                                                                           # braccio del pennello
    elbow, wrist = (-1.25, -.55, .55), (-1.95, -.95, -.55)
    for d in (-.17, .17):
        mc_bar(br, R, (0, d, 0), (elbow[0], elbow[1]+d, elbow[2]), .115, '#6B7182'); mc_bar(br, R, (elbow[0], elbow[1]+d, elbow[2]), (wrist[0], wrist[1]+d, wrist[2]), .095, '#6B7182')
    for k in range(1, 5):                                                                               # traversi del traliccio
        t = k/5; mc_bar(br, R, (elbow[0]*t, elbow[1]*t-.17, elbow[2]*t), (elbow[0]*t, elbow[1]*t+.17, elbow[2]*t), .040, BRONZE)
    sp_rope(br, [(.05, 0, .42), (elbow[0]*.55, elbow[1]*.55, elbow[2]+.42), (elbow[0], elbow[1], elbow[2]+.30)], .075, BRONZE)    # pistone
    sp_rope(br, [(.05, 0, .42), (elbow[0]*.30, elbow[1]*.30, elbow[2]*.30+.42)], .115, IRONC)
    for p, r in (((0, 0, 0), .30), (elbow, .34), (wrist, .24)):
        mc_gear(br, R, r, (p[0], p[1]+.25, p[2]), 'y', BRASSC, 12); mc_disc(br, BRASSC, r*.85, .46, p, 'y'); mc_disc(br, IRONC, r*.30, .66, p, 'y', 10)
    mc_bar(br, R, wrist, (wrist[0], wrist[1], wrist[2]-.22), .12, IRONC)
    bx, by, bz = wrist[0], wrist[1], wrist[2]-.34
    board(br, R, (bx, by, bz), (1.90, .52, .30), '#9A6238')                                             # la testa del pennello
    for x in (-.80, 0, .80): board(br, R, (bx+x, by, bz), (.11, .56, .34), BRASSC)
    mc_bar(br, R, (bx-.55, by, bz+.14), (bx, by, bz+.34), .05, BRONZE); mc_bar(br, R, (bx+.55, by, bz+.14), (bx, by, bz+.34), .05, BRONZE)
    n = L3(34, 22, 12)
    for i in range(n):
        for j in (-.19, -.06, .07, .20):
            x = bx-.90+i*1.80/(n-1); l = R.uniform(.62, .86)
            sp_post(br, R, (x, by+j, bz-.13), (x+R.uniform(-.04, .04), by+j+R.uniform(-.04, .04), bz-l), .048, .016, '#12101A', .05)
    for i in range(L3(14, 9, 4)):                                                                       # inchiostro che cola
        x = bx-.85+i*1.70/L3(14, 9, 4)+R.uniform(-.04, .04); y = by+R.uniform(-.1, .1); z = bz-.45; l = R.uniform(.45, .90)
        with tint(br, '#0E0C18'): log(br, R, (x, y, z), (x, y, z-l), .042, .016, wob=.02)
        sp_round(br, '#0E0C18', [(.001, -.085, .9), (.048, -.052, 1.3), (.042, -.010, 1.2), (.017, .040, 1.0), (.001, .075, 1.0)], c=(x, y, z-l), n=L3(8, 6, 4))
    mover('brush_arm', br, (-.72, -.42, 3.15), 'y', 'rot', -35, 30, 'carriage')
    ln = MB()
    for d in (-.12, .12): mc_bar(ln, R, (0, d, 0), (.70, d-.25, .12), .095, '#6B7182'); mc_bar(ln, R, (.70, d-.25, .12), (1.10, d-.45, -.15), .080, '#6B7182')
    for p in ((0, 0, 0), (.70, -.25, .12)): mc_gear(ln, R, .24, (p[0], p[1]+.2, p[2]), 'y', BRASSC, 10); mc_disc(ln, BRASSC, .20, .36, p, 'y')
    c = (1.55, -.62, -.30); m = L3(36, 24, 12)
    for r, t, col in ((.70, .125, BRASSC), (.56, .055, BRONZE), (.82, .035, IRONC)):
        sp_rope(ln, [(c[0]+r*math.cos(a), c[1], c[2]+r*math.sin(a)) for a in (6.283*i/m for i in range(m+1))], t, col)
    mc_round(ln, '#8FD6E6', [(.001, -.11, 1.3), (.34, -.08, 1.2), (.58, 0, .95), (.34, .08, 1.05), (.001, .11, 1.1)], c, L3(30, 18, 10), None, 90)
    for i in range(8): a = 6.283*i/8; mc_disc(ln, IRONC, .065, .22, (c[0]+.70*math.cos(a), c[1], c[2]+.70*math.sin(a)), 'y', 8)
    for sg in (-1, 1): sp_rope(ln, [(c[0]-.30, c[1]+sg*.12, c[2]+.22), (c[0]-.12, c[1]+sg*.13, c[2]+.38), (c[0]+.05, c[1]+sg*.13, c[2]+.40)], .022, '#FFFFFF')
    mover('lens_arm', ln, (-.35, -.42, 3.10), 'z', 'rot', -40, 40, 'carriage')
    wl = MB()                                                                                           # il muro: a destra sbarre nere, a sinistra gia' cancellate
    for j in range(6):
        for i in range(L3(6, 6, 3)):
            w = 3.6/L3(6, 6, 3); x = -1.8+w*(i+.5) + (w*.25 if j % 2 else -w*.25)
            board(wl, R, (x, 0, .24+j*.48), (w-.03, .42, .455), R.choice(('#C9C4B8', '#BDB8AC', '#D4CFC2')))
    bars = ((-1.45, .5, 2.6), (-1.05, .25, 2.2), (-.65, .8, 2.65), (-.2, .3, 1.7), (.25, .3, 2.6), (.7, 1.1, 2.6), (1.1, .25, 2.3), (1.45, .6, 2.0))
    links = ((-.85, 2.45, .55), (.05, 2.0, .60), (.9, .8, .55), (1.25, 1.45, .45))
    for side in (-1, 1):
        y = side*.228
        for x, z0, z1 in bars:
            if x > -.3: board(wl, R, (x, y, (z0+z1)/2), (.17, .03, z1-z0), '#15141C')
            else:                                                                                       # cancellate: restano monconi sbiaditi
                board(wl, R, (x, y, z0+.22), (.17, .022, .42), '#8E8A88')
                for k in range(L3(5, 3, 0)): board(wl, R, (x+R.uniform(-.05, .05), y, z0+.55+k*.30), (R.uniform(.05, .12), .012, R.uniform(.07, .16)), R.choice(('#A9A49C', '#B4AFA6')))
        for x, z, w in links:
            board(wl, R, (x, y+side*.002, z), (w, .028, .15), '#15141C' if x > -.3 else '#A39E98')
        for k in range(L3(9, 6, 0)):                                                                    # scie d'inchiostro lasciate dalle setole
            board(wl, R, (-.95+R.uniform(-.15, .15), y+side*.004, 1.15+k*.19), (R.uniform(.5, 1.2), .010, .030), R.choice(('#4A4652', '#6A6670')), ry=R.uniform(-.05, .05))
    mover('wall', wl, (-2.6, -1.85, 0), 'z', 'slide', -2.9, 0)
    return mb, [((-4.0, -1.0, -.05), (4.0, 1.0, .12))]


def hold_archive_carousel(R):
    """L'archivio girevole (tav. 223): tamburo ottagonale di cassetti, scala a chiocciola e catena a pedale."""
    mb = MB()
    for r, z0, z1 in ((3.1, -.2, .22), (2.75, .22, .42)):
        mc_round(mb, STONEG, [(r, z0, .6), (r, z1-.06, .95), (r-.06, z1, 1.1), (.001, z1, .95)], (0, 0, 0), L3(32, 20, 12), PLASTER)
    mc_round(mb, IRONC, [(.20, .4, .8), (.16, 4.9, 1.0), (.001, 4.95, .9)], (0, 0, 0), 14, IRON)
    N = L3(22, 22, 11)                                                                                  # scala a chiocciola sul davanti e a destra
    pts_o, pts_i = [], []
    for i in range(N):
        a = math.radians(-205+i*250/(N-1)); z = .55+i*2.25/(N-1)
        board(mb, R, (2.45*math.cos(a), 2.45*math.sin(a), z), (.95, 2.6*math.radians(250/(N-1))*1.15, .07), '#6A4630', rz=a)
        pts_o.append((2.92*math.cos(a), 2.92*math.sin(a), z+.03)); pts_i.append((2.0*math.cos(a), 2.0*math.sin(a), z-.06))
        if i % L3(3, 3, 2) == 0: mc_bar(mb, R, (2.92*math.cos(a), 2.92*math.sin(a), .2), (2.92*math.cos(a), 2.92*math.sin(a), z), .040, IRONC)
    for p in pts_o: mc_bar(mb, R, p, (p[0], p[1], p[2]+.9), .018, IRONC)
    sp_rope(mb, [(p[0], p[1], p[2]+.92) for p in pts_o], .035, BRONZE); sp_rope(mb, pts_o, .05, IRONC); sp_rope(mb, pts_i, .05, IRONC)
    for k in range(5):                                                                                  # pianerottolo in cima
        a = math.radians(47+k*11); board(mb, R, (2.45*math.cos(a), 2.45*math.sin(a), 2.80), (.95, .50, .07), '#6A4630', rz=a)
    mc_rail(mb, R, [(2.92*math.cos(math.radians(d)), 2.92*math.sin(math.radians(d)), 2.83) for d in (45, 58, 71, 84, 97)], .9, IRONC, BRONZE)
    for d in (45, 97): a = math.radians(d); mc_bar(mb, R, (2.92*math.cos(a), 2.92*math.sin(a), .2), (2.92*math.cos(a), 2.92*math.sin(a), 2.8), .06, IRONC)
    dr = MB(); r = 1.78; side = 2*r*math.tan(math.pi/8)
    for f in range(8):
        a = 6.283*f/8
        with put(dr, r*math.cos(a), r*math.sin(a), 0, math.degrees(a)+90):
            board(dr, R, (0, .09, 2.15), (side, .10, 3.50), '#5A3A28')
            cols, rows = L3(5, 5, 3), L3(11, 11, 6); w, h = (side-.14)/cols, 3.36/rows
            for i in range(cols):
                for j in range(rows):
                    x, z = -side/2+.07+w*(i+.5), .47+h*(j+.5); out = .07 if (f*7+i*3+j*5) % 23 == 0 else 0
                    board(dr, R, (x, -.01-out, z), (w-.025, .06, h-.025), R.choice(('#A8703E', '#96602E', '#B47C48')))
                    if C.lod < 2: board(dr, R, (x, -.055-out, z), (w*.34, .035, .028), BRASSC)
            mc_bar(dr, R, (-side/2, -.02, .40), (-side/2, -.02, 3.90), .055, BRONZE)
    mc_round(dr, '#5A3A28', [(1.98, .24, .7), (2.0, .40, 1.0), (1.90, .46, .8), (.001, .46, .7)], (0, 0, 0), 8, WOODS[1])
    mc_round(dr, BRONZE, [(1.94, 3.86, .7), (2.06, 3.96, 1.1), (1.94, 4.06, .9)], (0, 0, 0), 8)
    mc_round(dr, '#566E9C', [(2.30, 4.02, .7), (1.70, 4.30, .95), (.95, 4.72, 1.05), (.34, 5.05, 1.12), (.001, 5.10, 1.0)], (0, 0, 0), 8, CLEAN)
    for f in range(8):
        a = 6.283*f/8; c, s = math.cos(a), math.sin(a)
        sp_rope(dr, [(rr*c, rr*s, z+.025) for rr, z in ((2.30, 4.02), (1.70, 4.30), (.95, 4.72), (.34, 5.05))], .035, BRONZE)
        mc_bar(dr, R, (2.02*c, 2.02*s, 3.92), (2.32*c, 2.32*s, 3.90), .028, IRONC)
        sp_round(dr, '#7FE0A0', [(.001, 0, .9), (.10, .04, 1.2), (.11, .17, 1.35), (.001, .20, 1.1)], c=(2.32*c, 2.32*s, 3.58), reg=FIRE, n=8)
        sp_round(dr, BRONZE, [(.13, 0, .9), (.06, .08, 1.1), (.001, .13, 1.0)], c=(2.32*c, 2.32*s, 3.77), n=8)
    for k in range(8):
        a = 6.283*k/8; sp_rope(dr, [(.30*math.cos(a), .30*math.sin(a), 5.08), (.42*math.cos(a), .42*math.sin(a), 5.35), (.12*math.cos(a), .12*math.sin(a), 5.55)], .028, IRONC)
    ring_cord(dr, 0, 0, 5.34, .42, .03, IRONC)
    mover('drum', dr, (0, 0, .08), 'z', 'rot', -180, 180)
    ge = MB(); mc_gear(ge, R, .46, (0, 0, 0), 'y', '#4A4A52', 14); mc_bar(ge, R, (0, -.05, 0), (.30, -.18, -.20), .030, IRONC); board(ge, R, (.34, -.20, -.22), (.30, .16, .05), '#8A5A36')
    mover('treadle', ge, (-.35, -3.05, .78), 'y', 'rot', 0, 360)
    for x in (-.68, -.02): mc_bar(mb, R, (x, -3.02, -.05), (x, -3.02, .80), .055, IRONC)
    sp_rope(mb, sag((-.72, -2.98, .78), (-1.75, -2.0, .46), .16), .045, IRONC); sp_rope(mb, sag((.02, -2.98, .78), (1.2, -2.35, .46), .12), .045, IRONC)
    return mb, [((-3.1, -3.1, -.05), (3.1, 3.1, .22)), ((-1.9, -1.9, .22), (1.9, 1.9, 4.0))]


# ---- rifinitura (fedelta' ai concept): ingranaggi, fregi, muschio e ghiaccio, entro gli stessi ingombri ----
MOSSC, ICEC = ('#86A83E', '#A3BD4C', '#6F9436'), ('#CFE7F2', '#E6F4FA', '#B8DAEC')


def muschio(mb, R, c, r, n=5, wall=0.0):
    """Cuscini di muschio: cupole schiacciate a grappolo attorno a `c`; `wall` le fa colare verso il basso."""
    for k in range(L3(n, max(2, n//2), 1)):
        a = R.uniform(0, 6.283); d = R.uniform(0, r); q = r*R.uniform(.35, .65)
        p = (c[0]+d*math.cos(a), c[1]+d*math.sin(a), c[2]-wall*R.uniform(0, 1))
        sp_round(mb, R.choice(MOSSC), [(q, -q*.18, .7), (q*.82, q*.12, .95), (q*.45, q*.30, 1.1), (.001, q*.34, 1.15)], c=p, n=L3(9, 6, 5))


def ghiaccioli(mb, R, a, b, n, lo=.08, hi=.30):
    """Ghiaccioli appesi lungo il segmento a-b."""
    a, b = Vector(a), Vector(b)
    for k in range(L3(n, n//2, 0)):
        p = a.lerp(b, (k+R.uniform(.2, .8))/L3(n, n//2, 1)); l = R.uniform(lo, hi)
        with tint(mb, R.choice(ICEC)): log(mb, R, p+Vector((0, 0, .02)), p-Vector((0, 0, l)), .030, .003, wob=.03)


def fregiatura(mb, R, pts, col, col2, step=.16, r=.035):
    """Fregio: borchie tonde alternate a losanghe lungo una spezzata."""
    i = 0
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); m = max(1, int((b-a).length/L3(step, step*2, 9)))
        for k in range(m):
            p = a.lerp(b, (k+.5)/m); i += 1
            q = r if i % 2 else r*.62
            sp_round(mb, col if i % 2 else col2, [(.001, -q, .7), (q, 0, 1.05), (.001, q, 1.2)], c=p, n=L3(8, 6, 4))


def orn_marsh(R, mb, parts):
    H, cx, cy = 3.6, .45, .35
    for sg in (-1, 1): fregiatura(mb, R, [(-1.9, sg*1.37, H), (1.9, sg*1.37, H)], BRASSC, '#8A6A46', .22, .045)
    for sx in (-1, 1):
        for sy in (-1, 1):
            hip = (sx*1.35, sy*1.05, H-.15); knee = (sx*2.05, sy*1.45, 1.75)
            mc_gear(mb, R, .24, (hip[0]+sx*.14, hip[1], hip[2]), 'x', RUSTC, 10); mc_gear(mb, R, .20, (knee[0]+sx*.12, knee[1], knee[2]), 'x', BRASSC, 9)
            for z in (.62, .72, .82): ring_cord(mb, sx*1.80+sx*.005*z, sy*1.55, z, .125, .022, ROPE)
            muschio(mb, R, (sx*1.80, sy*1.55, .24), .30, 5)
    for k, (y, z, r) in enumerate(((-.82, H+.92, .17), (.20, H+.86, .25), (.55, H+.45, .15))): mc_gear(mb, R, r, (1.86, y, z), 'x', BRASSC if k % 2 else RUSTC, 10)
    mc_disc(mb, WOODM, .12, .95, (1.86, -.30, H+.55), 'y', 12)
    for k in range(6): ring_cord(mb, 1.86, -.30, H+.55, .13, .016, ROPE) if k == 0 else sp_rope(mb, [(1.86+.13*math.cos(a), -.52+k*.08, H+.55+.13*math.sin(a)) for a in (6.283*i/12 for i in range(13))], .018)
    for x in (-1.75, 1.75): mc_bar(mb, R, (x, -1.3, H+.9), (x, -1.3, H+2.0), .03, '#5E4830'); sp_round(mb, '#FFB04A', [(.001, -.11, .9), (.09, -.04, 1.2), (.08, .08, 1.3), (.001, .11, 1.1)], c=(x, -1.38, H+1.55), reg=FIRE, n=8)
    for k in range(L3(16, 9, 4)):
        a = 6.283*k/16; sp_rope(mb, [(cx+1.48*math.cos(a), cy+1.48*math.sin(a), H+1.55), (cx+1.56*math.cos(a), cy+1.56*math.sin(a), H+1.30-R.uniform(0, .12))], .025, THATCHC)


def orn_forest(R, mb, parts):
    D = 1.25
    for k in range(18):
        a = 6.283*k/18+.1
        muschio(mb, R, (1.55*math.cos(a), 1.55*math.sin(a), R.uniform(.25, .95)), .24, 4, .22)
    for k in range(9):
        a = 6.283*k/9+.2; muschio(mb, R, (2.15*math.cos(a), 2.15*math.sin(a), .12), .30, 5)
    for k in range(14):
        a = 6.283*k/14; p = (2.47*math.cos(a), 2.47*math.sin(a), D-.08); q = (2.47*math.cos(a+6.283/14), 2.47*math.sin(a+6.283/14), D-.08)
        sp_rope(mb, sag(p, q, .24), .020, ROPE)
        if k % 3 == 0:                                                                                  # rampicanti
            for j in range(L3(7, 4, 2)): sp_round(mb, R.choice(MOSSC), [(.07, 0, .8), (.001, .03, 1.2)], c=(p[0]+R.uniform(-.1, .1), p[1]+R.uniform(-.1, .1), D-.12-j*.13), n=5)
    for k in range(24):                                                                                 # muschio sul bordo del palco, dove si vede
        a = 6.283*k/24+.05; c = (2.56*math.cos(a), 2.56*math.sin(a), D+.05)
        if k % 3 != 2 and not (abs(math.degrees(a) % 360-270) < 20): muschio(mb, R, c, .22, 5)
    tt = parts['turntable']
    with put(tt, 0, .25, 1.90, 0, 104):                                                                 # cerchi e doghe dentro la tromba
        m = L3(36, 22, 12)
        for r, z in ((2.02, 1.93), (1.62, 1.72), (1.18, 1.38), (.72, .84)):
            sp_rope(tt, [(r*math.cos(a), r*math.sin(a), z+.04) for a in (6.283*i/m for i in range(m+1))], .028, '#5A2A1A')
        for i in range(L3(16, 12, 6)):
            a = 6.283*i/L3(16, 12, 6); sp_rope(tt, [(rr*math.cos(a), rr*math.sin(a), z+.03) for rr, z in ((2.22, 2.04), (1.45, 1.63), (.90, 1.05), (.52, .40))], .018, '#C9A06A')
    mc_gear(tt, R, .34, (1.16, .25, 1.9), 'x', RUSTC, 12); mc_gear(tt, R, .24, (-1.16, .25, 1.55), 'x', BRASSC, 10); mc_gear(tt, R, .40, (1.20, .05, .55), 'x', BRASSC, 14)
    for i in range(L3(24, 16, 0)):
        a = 6.283*i/L3(24, 16, 1); sp_round(tt, BRASSC, [(.001, -.02, .7), (.045, 0, 1.1), (.001, .04, 1.2)], c=(1.44*math.cos(a), 1.44*math.sin(a), .16), n=6)
    with put(tt, 0, .25, 1.90, 0, 104):
        for r, z in ((2.29, 2.04),):
            for i in range(L3(28, 14, 0)):
                a = 6.283*i/L3(28, 14, 1); sp_round(tt, BRASSC, [(.001, -.03, .8), (.05, 0, 1.15), (.001, .05, 1.2)], c=(r*math.cos(a), r*math.sin(a), z), n=6)


def orn_field(R, mb, parts):
    Z = 1.05
    for sg in (-1, 1):
        hull = lambda x, dz: (x, sg*1.31*(1-abs(x/3.3)**2.2), Z+.45+dz+.63*abs(x/3.3)**3)
        fregiatura(mb, R, [hull(-2.7+i*.54, 0) for i in range(11)], BRASSC, '#B5683A', .17, .042)
        sp_rope(mb, [hull(-2.9+i*.58, -.16) for i in range(11)], .028, '#8A4A2A')
    for x, y, c in ((1.55, .45, '#B9975F'), (1.95, .48, '#A88A58'), (1.72, .02, '#8A6A46')):
        board(mb, R, (x, y, Z+.82), (.36, .34, .34), c, rz=R.uniform(-.3, .3))
        for dz in (-.10, .10): board(mb, R, (x, y, Z+.82+dz), (.38, .36, .03), IRONC, rz=0)
    for k in range(3):
        x = .95+k*.26; mc_round(mb, '#C9A877', [(.001, 0, .7), (.15, .05, 1.0), (.17, .22, 1.1), (.05, .36, 1.0), (.001, .40, .9)], (x, -.55, Z+.64), 10)
    mc_gear(mb, R, .22, (-2.72, .42, Z+.92), 'x', BRASSC, 9); mc_bar(mb, R, (.55, 0, Z+5.2), (.55, 0, Z+5.45), .03, IRONC)
    board(mb, R, (.80, 0, Z+5.30), (.46, .02, .22), VERMIL)


def orn_mountain(R, mb, parts):
    for sy in (-1.25, 1.25):
        for z, r in ((.45, .55), (1.00, .48), (1.55, .42), (2.05, .36)):
            for a in (R.uniform(0, 6.28), R.uniform(0, 6.28)): muschio(mb, R, (r*.8*math.cos(a), sy+r*.8*math.sin(a), z), .22, 4, .12)
        for a in range(5): muschio(mb, R, (R.uniform(-.8, .8), sy+R.uniform(-.35, .35), .05), .28, 4)
        mc_gear(mb, R, .40, (0, sy*1.23, 2.4), 'y', BRONZE, 14)
        fregiatura(mb, R, [(.45*math.cos(a), sy*1.20, 2.4+.45*math.sin(a)) for a in (3.6+i*.45 for i in range(6))], BRONZEG, SLATE, .15, .04)
    for sx in (-4.9, 4.9):
        for k in range(9): muschio(mb, R, (sx+R.uniform(-.5, .5), R.uniform(-1.05, 1.05), R.choice((.35, .95, 1.55))), .24, 4, .25)
        for y in (-1.05, 1.05): muschio(mb, R, (sx+(.35 if sx < 0 else -.35), y, 2.28), .20, 4)
    br_ = parts['span']
    for k in range(26):
        x = R.uniform(-4.4, 4.4); muschio(br_, R, (x, R.choice((-.87, .87)), R.choice((.02, -.10))), .15, 4, .10)
    for sx in (-4.9, 4.9):
        for k in range(8): muschio(mb, R, (sx+(.55 if sx < 0 else -.55)*R.choice((1, -1)), R.uniform(-1.05, 1.05), 2.30), .22, 5, .30)
    mc_gear(mb, R, .26, (4.9, -1.30, 2.52), 'y', RUSTC, 10)
    br = parts['span']
    for sy in (-.89, .89): fregiatura(br, R, [(-4.4, sy, -.16), (4.4, sy, -.16)], BRONZE, SLATE, .28, .05)
    for sy in (-.80, .80):
        for x0 in (-3.9, -2.3, 1.1, 2.7):
            for k in (0, 3): sp_round(br, BRONZE, [(.06, 0, .8), (.07, .06, 1.1), (.001, .13, 1.2)], c=(x0+k*.40, sy, .80), n=L3(8, 6, 4))


def orn_coast(R, mb, parts):
    for k in range(L3(40, 20, 8)):                                                                      # conchiglie e coralli sui gradini
        a = R.uniform(0, 6.283); r, z = R.choice(((2.10, .31), (1.60, .63), (1.18, .93)))
        sp_round(mb, R.choice((CORAL, '#EADFC8', TEAL)), [(.001, 0, .8), (.09, .01, 1.0), (.05, .08, 1.15), (.001, .10, 1.2)], c=(r*math.cos(a), r*math.sin(a), z-.02), n=7)
    for k in range(7):
        a = 6.283*k/7+.3; r = 2.05
        for j in range(3):
            with tint(mb, R.choice((CORAL, TEAL))): limb(mb, R, [(r*math.cos(a), r*math.sin(a), .28), (r*math.cos(a)+R.uniform(-.15, .15), r*math.sin(a)+R.uniform(-.15, .15), .55), (r*math.cos(a)+R.uniform(-.25, .25), r*math.sin(a)+R.uniform(-.25, .25), R.uniform(.65, .92))], lambda t: lerp(.06, .02, t), CORAL, 6, .1, .05, 0, 3)
    tu = parts['turret']
    for sx in (-1, 1):
        mc_gear(tu, R, .46, (sx*2.0, -.05, 2.55), 'x', BRASSC, 16); mc_gear(tu, R, .26, (sx*1.95, -.02, 1.90), 'x', BRONZE, 10)
    for i in range(L3(40, 24, 0)):
        a = -2.45+4.9*i/L3(40, 24, 1); sp_round(tu, BRASSC, [(.001, -.03, .8), (.05, 0, 1.1), (.001, .05, 1.2)], c=(1.92*math.sin(a), -.075, 2.55-1.92*math.cos(a)), n=6)
    di = parts['dish']
    for i in range(12):
        a = 6.283*i/12; sp_round(di, BRONZEG, [(.001, -.05, .8), (.08, 0, 1.1), (.001, .06, 1.2)], c=(1.66*math.cos(a), -.30, 1.66*math.sin(a)), n=8)
    mc_gear(di, R, .28, (0, -.58, 0), 'y', BRASSC, 12)


def orn_floe(R, mb, parts):
    Z, X0, X1, W = .78, -2.0, 1.55, 1.05
    E, T = Z+1.45, Z+2.35
    for sg in (-1, 1):
        ghiaccioli(mb, R, (X0-.45, sg*(W+.38), E-.13), (X1+.45, sg*(W+.38), E-.13), 34, .10, .42)
        ghiaccioli(mb, R, (X0, sg*(W+.07), Z+.02), (X1, sg*(W+.07), Z+.02), 16, .06, .22)
        ghiaccioli(mb, R, (-2.45, sg*1.29, Z-.01), (2.45, sg*1.29, Z-.01), 26, .08, .30)
        ghiaccioli(mb, R, (-2.4, sg*1.25, .24), (1.4, sg*1.25, .22), 14, .03, .10)
        for x in (-2.6, -1.4, 0, 1.3, 2.45):
            sp_round(mb, SNOWC, [(.001, -.03, .9), (.20, 0, 1.0), (.13, .07, 1.12), (.001, .09, 1.18)], c=(x+R.uniform(-.2, .2), sg*1.25, .20), n=8)
    for x in (X0-.45, X1+.45):
        pts = [Vector((x, -math.cos(math.pi*v/10)*(W+.38), E-.12+(T-E+.20)*math.sin(math.pi*v/10)**.72)) for v in range(11)]
        sp_rope(mb, [p+Vector((0, 0, .03)) for p in pts], .085, SNOWC)
        for a, b in zip(pts, pts[1:]): ghiaccioli(mb, R, a, b, 3, .08, .24)
    for k in range(L3(22, 12, 4)):
        u = R.random(); v = R.uniform(.28, .72)
        p = (lerp(X0-.45, X1+.45, u), -math.cos(math.pi*v)*(W+.38), E-.10+(T-E+.20)*math.sin(math.pi*v)**.72)
        sp_round(mb, SNOWC, [(.20, -.04, .9), (.16, .02, 1.05), (.001, .06, 1.15)], c=p, n=9)
    m = L3(30, 18, 10)
    sp_rope(mb, [(.75+.47*math.cos(a), -W-.07, Z+.95+.47*math.sin(a)) for a in (6.283*i/m for i in range(m+1))], .035, BRASSC)
    fregiatura(mb, R, [(X0, -W-.05, Z+1.40), (-1.45, -W-.05, Z+1.40)], BRASSC, BONEC, .14, .04)
    fregiatura(mb, R, [(X0, -W-.05, Z+.20), (-1.45, -W-.05, Z+.20)], BRASSC, BONEC, .14, .04)


def orn_engine(R, mb, parts):
    ca = parts['carriage']
    for x, y, z, r in ((-.30, -.36, 2.15, .16), (-.82, -.36, 1.45, .14), (-.34, -.36, 3.10, .19), (.55, -.70, .62, .17), (-1.05, -.70, .62, .20), (.95, -.70, .95, .13)):
        mc_gear(ca, R, r, (x, y, z), 'y', BRASSC if r < .18 else RUSTC, 10)
    for x, z, h in ((-.92, 2.2, 1.2), (-.18, 1.9, 1.5)):
        sp_rope(ca, [(x, -.37, z), (x, -.37, z+h*.5), (x+.08, -.37, z+h)], .045, BRONZE)
        for k in range(3): mc_disc(ca, BRASSC, .07, .12, (x+.03*k, -.37, z+h*k/3), 'y', 8)
    fregiatura(ca, R, [(-1.2, -.71, .46), (1.2, -.71, .46)], BRASSC, VERMIL, .18, .04)
    fregiatura(ca, R, [(-.93, -.40, 3.55), (-.17, -.40, 3.55)], BRASSC, BRONZE, .13, .045)
    for z, r in ((3.68, .10), (3.86, .06)): sp_round(ca, BRASSC, [(r, 0, .8), (r*.8, r, 1.1), (.001, r*1.5, 1.2)], c=(-.55, 0, z), n=10)
    sp_round(ca, '#FFB04A', [(.001, -.14, .9), (.11, -.05, 1.2), (.10, .09, 1.3), (.001, .13, 1.1)], c=(.95, -.62, 1.65), reg=FIRE, n=9)
    mc_bar(ca, R, (.95, -.62, 1.2), (.95, -.62, 1.52), .025, IRONC); mc_disc(ca, BRONZE, .13, .09, (.95, -.62, 1.80), 'z', 10)
    for x, y, z, r in ((-.55, .36, 1.35, .34), (-.22, .36, 1.90, .23), (-.86, .36, 2.05, .19), (-.55, .36, 2.70, .26), (.20, .72, .95, .27), (-.95, .72, .62, .20)):
        mc_gear(ca, R, r, (x, y, z), 'y', BRASSC if r < .25 else RUSTC, 10)
    sx, sy = .92, .14                                                                                   # posto di guida
    board(ca, R, (sx, sy, 1.02), (.66, .70, .14), VERMIL); board(ca, R, (sx+.34, sy, 1.55), (.13, .70, 1.05), VERMIL, ry=.14)
    for d in (-.37, .37):
        mc_bar(ca, R, (sx-.28, sy+d, 1.30), (sx+.34, sy+d, 1.34), .045, BRASSC); mc_bar(ca, R, (sx-.26, sy+d, .70), (sx-.26, sy+d, 1.30), .040, BRASSC)
    sp_round(ca, BRASSC, [(.09, 0, .9), (.06, .09, 1.15), (.001, .14, 1.2)], c=(sx+.42, sy, 2.08), n=10)
    mc_bar(ca, R, (.22, .10, .68), (.40, .10, 1.42), .045, IRONC)
    m = L3(20, 14, 8)
    sp_rope(ca, [(.40, .10+.30*math.cos(a), 1.46+.30*math.sin(a)) for a in (6.283*i/m for i in range(m+1))], .045, BRASSC)
    for a in (0, 2.094, 4.189): mc_bar(ca, R, (.40, .10, 1.46), (.40, .10+.30*math.cos(a), 1.46+.30*math.sin(a)), .022, BRASSC)


def orn_archive(R, mb, parts):
    for k in range(L3(36, 18, 8)):                                                                      # conci del basamento
        a = 6.283*k/L3(36, 18, 8); board(mb, R, (3.09*math.cos(a), 3.09*math.sin(a), .02), (.05, .46, .30), R.choice(('#9A978F', '#84827C', '#A8A49A')), rz=a)
    for x, y, z, r in ((-1.0, -2.85, .55, .30), (.45, -2.85, .50, .24), (.90, -2.70, .72, .17)):
        mc_gear(mb, R, r, (x, y, z), 'y', BRASSC if r < .2 else '#4A4A52', 12)
    mc_disc(mb, IRONC, .10, 1.7, (-.3, -2.85, .52), 'x', 10)
    dr = parts['drum']
    for z in (.62, 2.18, 3.72):
        pts = [(1.90*math.cos(a), 1.90*math.sin(a), z) for a in (6.283*(i+.5)/8 for i in range(9))]
        fregiatura(dr, R, pts, BRASSC, BRONZE, .20, .045)
    for f in range(8):
        a = 6.283*f/8; c, s = math.cos(a), math.sin(a)
        for k in range(5): sp_round(dr, BRASSC, [(.001, 0, .8), (.05, .03, 1.1), (.001, .16, 1.2)], c=(2.16*c+.04*k*math.cos(a+1.6), 2.16*s+.04*k*math.sin(a+1.6), 3.97+.02*k), n=5) if k == 2 else None
        sp_rope(dr, sag((2.30*c, 2.30*s, 4.02), (2.30*math.cos(a+.785), 2.30*math.sin(a+.785), 4.02), .20), .022, IRONC)


def rifinito(f, orna):
    def g(R):
        MATTER_ON[0] = True
        try:
            mb, boxes = f(R)
            orna(R, mb, {m[0]: m[1] for m in MOVERS})
        finally:
            MATTER_ON[0] = False
        return mb, boxes
    g.__name__ = f.__name__
    return g


MACHINES = {f.__name__: sp_seeded(rifinito(f, o)) for f, o in (
    (marsh_stilt_dredger, orn_marsh), (forest_listening_horn, orn_forest), (field_wind_wagon, orn_field), (mountain_tip_bridge, orn_mountain),
    (coast_moon_mirror, orn_coast), (floe_sledge_house, orn_floe), (hold_correcting_engine, orn_engine), (hold_archive_carousel, orn_archive))}
BARE |= {k for k in MACHINES if k.startswith(('floe_', 'hold_'))}
