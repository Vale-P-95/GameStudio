# Pezzo forest_* mancante dalle tavole di Cedar Deep (estensione 5, dettagli 5).
BRIDGE = {}


# ---------- passerella di assi e corde fra i cedri (tavola estensione 3 in alto a destra, estensione 4). Prefisso br_.
# Campata lungo X da -BR_H a +BR_H, piano a BR_Z. L'estremo -X si appoggia a forest_tree_platform, l'estremo +X ha le
# mensole attorno a un fusto di raggio 1 centrato in x = BR_H+1 (l'albero lo mette il gioco). Nessuna collisione.
# Il nome della funzione non e' il nome del pezzo: forest_rope_bridge in cedar.py e' la fabbrica dei ponti lunghi.
BR_H, BR_Z, BR_W, BR_SAG = 3.5, 4.5, 1.2, .22
BR_Y = BR_W/2+.08                                  # pali e corde appena fuori dalle assi


def br_z(x):
    return BR_Z-BR_SAG*(1-min(1., abs(x)/BR_H)**2)


def br_rope(mb, pts, r, col='#B89055'):
    """Corda a tubo semplice, a fasce chiare e scure: molto piu' leggera dei trefoli di cord()."""
    n = L3(4, 4, 3)
    vs, cs = [], []
    for i, p in enumerate(pts):
        d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized()
        s = d.orthogonal().normalized()
        t = d.cross(s)
        for k in range(n):
            a = 6.2832*k/n
            vs.append(p+(s*math.cos(a)+t*math.sin(a))*r)
            cs.append(.72 if i % 2 else 1.05)
    with tint(mb, col):
        mb.add(vs, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(pts)-1) for k in range(n)],
               [uv(PLASTER, .5, .5)]*len(vs), cs)


def br_span(R):
    """Passerella di 7 m: assi e corde, corrimano con leggera pancia, mensole sul fusto dalla parte +X."""
    mb = MB()
    H, Z = BR_H, BR_Z
    wood = ('#8A4A26', '#9A5A30', '#7C4022', '#A8683A')
    # assi di traverso
    n = L3(24, 16, 8)
    for i in range(n):
        x = -H+2*H*(i+.5)/n
        sl = math.atan2(br_z(x+.1)-br_z(x-.1), .2)
        with tint(mb, R.choice(wood)):
            plank(mb, R, (x, R.uniform(-.035, .035), br_z(x)-.035), (2*H/n*(.84 if C.lod < 2 else .93), BR_W*R.uniform(.94, 1.07), .065),
                  Matrix.Rotation(-sl, 4, 'Y') @ Matrix.Rotation(R.gauss(0, .025), 4, 'Z'), long=1)
    # due corde portanti sotto le assi
    k = L3(14, 9, 4)
    xs = [-H+2*H*i/k for i in range(k+1)]
    for y in (-BR_W*.38, BR_W*.38):
        br_rope(mb, [Vector((x, y, br_z(x)-.10)) for x in xs], .035)
    # corrimano, corda di mezzo e tiranti
    top = lambda x: br_z(x)+1.02-.10*(1-(x/H)**2)
    for sg in (-1, 1):
        y = sg*BR_Y
        br_rope(mb, [Vector((x, y, top(x))) for x in xs], .028)
        if C.lod < 2:
            br_rope(mb, [Vector((x, y, br_z(x)+.50-.06*(1-(x/H)**2))) for x in xs], .018)
            for x in (-2.1, -.7, .7, 2.1):
                br_rope(mb, [Vector((x, y, top(x))), Vector((x, sg*BR_W*.44, br_z(x)-.09))], .014)
    # pali alle due estremita' e traverse di appoggio
    for x in (-H+.08, H-.15):
        for sg in (-1, 1):
            p = Vector((x, sg*BR_Y, 0))
            cc_beam(mb, R, p+Vector((0, 0, Z-.34)), p+Vector((0, 0, Z+1.14)), .065, CC_WOOD, seg=1)
            if C.lod < 2:
                tp_lash(mb, p+Vector((0, 0, Z+1.02)), .074, 3)
        cc_beam(mb, R, (x, -BR_Y-.14, Z-.17), (x, BR_Y+.14, Z-.17), .095, CC_DARK, seg=1)
    # +X: collare di travi, mensole a raggiera e puntoni attorno al fusto (raggio 1)
    cx = H+1.
    pol = lambda a, r, z: Vector((cx+math.cos(math.radians(a))*r, math.sin(math.radians(a))*r, z))
    ring = L3(8, 8, 6)
    for i in range(ring):
        a, b = pol(360*i/ring, 1.11, Z-.20), pol(360*(i+1)/ring, 1.11, Z-.20)
        d = (b-a).normalized()*.06
        cc_beam(mb, R, a-d, b+d, .085, CC_DARK, seg=1)
    for a in (148, 180, 212):
        cc_beam(mb, R, pol(a, .92, Z-.30), pol(a, 1.48, Z-.30), .085, CC_WOOD, seg=1)
        cc_beam(mb, R, pol(a, .96, Z-1.35), pol(a, 1.38, Z-.36), .075, CC_WOOD, seg=1)
        if C.lod < 2:
            cc_beam(mb, R, pol(a, 1.04, Z-1.55), pol(a, 1.04, Z-.34), .06, CC_DARK, seg=1)
    if C.lod < 2:                                  # corda che stringe i ritti al fusto
        m = L3(16, 10, 0)
        for z in (Z-1.42, Z-.55):
            br_rope(mb, [pol(360*i/m, 1.09, z) for i in range(m+1)], .022)
    cp_seed(mb)                                    # filo invisibile: senza, il kit sarebbe la prima superficie e Godot ne perde i colori
    return mb, []


BRIDGE['forest_rope_bridge'] = br_span
BARE.add("forest_tool_shed")                       # pavimento di assi: i ciuffi lo bucherebbero, li mette la tettoia fuori dal bordo
BARE.update(BRIDGE)                                # sta in aria: niente erba ai piedi
