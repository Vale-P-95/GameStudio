"""Eight Vales, bassa valle (tavole approvate il 24/12): tintori, gelsi, frutteto, forno e stagno.
Fronte verso -Y, origine al centro a terra, metri. Riusa es_*, el_*, en_*, eg_*; nomi interni col prefisso ev_.
Ogni pezzo ha due generatori seminati dal nome (el_rng): i LOD coincidono."""
EV_DYES = {'blu': '#2440C8', 'rosso': '#C4241C', 'giallo': '#F0A818', 'indaco': '#232C78'}


def ev_disc(mb, c, rx, ry, col, n=14, k=1., a0=0., notch=0.):
    """Disco piatto rivolto in alto; notch = spicchio mancante (foglia di ninfea)."""
    c = Vector(c)
    vs = [c]+[c+Vector((math.cos(a0+notch+(6.2832-2*notch)*i/n)*rx, math.sin(a0+notch+(6.2832-2*notch)*i/n)*ry, 0)) for i in range(n+1)]
    es_add(mb, vs, [(0, i, i+1) for i in range(1, n+1)], col, ks=[k*1.12]+[k*.9]*(n+1))


def ev_basket(mb, p, r, h, col='#D4AC66'):
    """Cesto intrecciato leggero."""
    eg_wicker(mb, p, ((0, 0), (r*.86, .005), (r, h*.5), (r*1.04, h)), col, L3(14, 10, 7), rims=((r*1.05, h, r*.09),))


def ev_vat(mb, R, x, y, r, h, glaze, dye):
    """Tino di ceramica panciuto con labbro, colatura di tinta e superficie del bagno."""
    n = L3(20, 13, 8); d = EV_DYES[dye]
    with put(mb, x, y, .05):
        es_rev(mb, ((0, 0, .5), (r*.72, 0, .6), (r*.98, h*.32, .85), (r*1.06, h*.62, 1.05), (r*.92, h*.90, .95), (r*.90, h, 1.1)), n, glaze, smooth=True)
        es_rev(mb, ((r*.90, h, 1.1), (r*.98, h+.04, 1.2), (r*.90, h+.07, 1.15), (r*.78, h+.05, .8), (r*.76, h-.10, .4)), n, glaze, smooth=True)
        ev_disc(mb, (0, 0, h-.035), r*.80, r*.80, d, n, 1.05)
        for z in (h*.30, h*.82): es_ring(mb, (0, 0, z), r*(1.0 if z < h*.5 else 1.0), .018, '#6A5238', 'z', L3(20, 12, 8))
        if C.lod < 2:                                                                             # colature sul fianco davanti
            for i, a in enumerate((-2.0, -1.35, -.8)):
                l = R.uniform(.14, .34); p = lambda q, z: Vector((math.cos(q)*r*1.075, math.sin(q)*r*1.075, z))
                es_add(mb, [p(a-.045, h*.92), p(a-.012, h*.92-l), p(a+.012, h*.92-l), p(a+.045, h*.92)], [(0, 1, 2, 3)], d, .9)


def mountain_dye_vats(_):
    """Piazzola dei tintori: quattro tini di tinta su lastre, bastoni per rimestare, orci, matasse e teli piegati."""
    mb = MB(); S, R = el_rng('mountain_dye_vats')
    for i in range(5):                                                                             # lastricato irregolare
        for j in range(4):
            x, y = -1.36+i*.68+S.uniform(-.05, .05)+(j % 2)*.1, -.96+j*.62+S.uniform(-.04, .04)
            if abs(x/1.75)**3+abs(y/1.35)**3 > .92: continue
            el_block(mb, S, (x, y, .02), (.66, .60, .07), S.uniform(-7, 7), S.choice(('#9C988E', '#8C8A86', '#A8A294')), .1, 0 if C.lod else None)
    vats = ((-.82, .44, .46, .72, '#4E6A8C', 'blu'), (.10, .66, .44, .78, '#86553C', 'rosso'), (.96, .34, .45, .66, '#5A6478', 'giallo'), (.10, -.36, .52, .74, '#34508C', 'indaco'))
    for x, y, r, h, glaze, dye in vats: ev_vat(mb, R, x, y, r, h, glaze, dye)
    for (x, y, r, h, glaze, dye), (dx, dy) in zip(vats, ((-.42, .1), (.2, .36), (.46, -.06), (-.34, -.2))):
        a, b = Vector((x, y, h-.12)), Vector((x+dx*1.25, y+dy*1.25, h+.62))
        es_tube(mb, [a, b], [.028, .022], '#9A7248', L3(6, 4, 3))
        es_tube(mb, [a, a.lerp(b, .22)], .032, EV_DYES[dye], L3(6, 4, 3))
    for x, y, col in ((-.6, -.52, 'blu'), (.72, -.2, 'giallo'), (-.2, .1, 'rosso'), (.6, -.75, 'indaco')):  # schizzi per terra
        for k in range(L3(3, 2, 1)): ev_disc(mb, (x+R.uniform(-.18, .18), y+R.uniform(-.14, .14), .062+.001*k), R.uniform(.05, .14), R.uniform(.04, .09), EV_DYES[col], L3(9, 7, 5), .8)
    # panca coi teli piegati
    for sx in (-1, 1):
        for sy in (-1, 1): es_wood(mb, R, (1.08+sx*.36, -.66+sy*.20, .22), (.08, .08, .38), '#7E5432', 2)
    es_wood(mb, R, (1.08, -.66, .45), (.94, .56, .07), '#96683E', 0)
    for x, y, z, col in ((.84, -.66, .52, '#2440C8'), (.84, -.65, .59, '#C4241C'), (.85, -.67, .66, '#F0A818'), (1.30, -.66, .52, '#2E8E7A'), (1.31, -.68, .59, '#7A3E9A')):
        es_block(mb, R, (x, y, z), (.40, .44, .07), col, R.uniform(-7, 7), jit=.05, bev=.025, r=PLASTER, k=1.)
    # secchio, orci delle polveri, cesto di matasse
    eg_bucket(mb, R, -1.22, -.30, .05, .19, .30)
    for x, y, r, h, col in ((-1.30, .14, .13, .27, '#8A6A50'), (1.52, -.12, .12, .24, '#5A6070'), (-.44, -.90, .11, .20, '#9A7A52')):
        es_rev_at = ((0, 0, .6), (r*.75, 0, .7), (r, h*.45, 1.0), (r*.55, h*.85, 1.1), (r*.72, h, 1.15), (0, h*.94, .5))
        with put(mb, x, y, .05): es_rev(mb, es_rev_at, L3(14, 9, 6), col, smooth=True)
    eg_wicker(mb, (-.92, -.72, .05), ((0, 0), (.22, .005), (.27, .16), (.29, .26)), n=L3(18, 12, 7), rims=((.29, .26, .022),))
    for i, col in enumerate(('#2440C8', '#C4241C', '#F0A818', '#2E8E7A', '#E6D8B8')):
        a = 1.26*i; es_ring(mb, (-.92+math.cos(a)*.12, -.72+math.sin(a)*.11, .29+.02*(i % 3)), .09, .042, col, 'z' if i % 2 else 'x', L3(12, 8, 6))
    es_grass(mb, R, [(-1.75, -.6), (-1.6, .9), (.1, 1.35), (1.7, .8), (1.75, -.8), (.0, -1.33), (-1.0, -1.22), (.95, -1.2)], 1.0)
    boxes = [((x-r, y-r, -.2), (x+r, y+r, h+.12)) for x, y, r, h, *_2 in vats]
    return mb, boxes+[((.6, -.95, -.2), (1.56, -.37, .7))]


def ev_hung(mb, R, x, w, z, front, back, col, hem, ph):
    """Telo tinto a cavallo della canna: lembo davanti lungo, lembo dietro corto, pieghe verticali."""
    L = front+back+.14
    def f(u, v):
        s_ = v*L
        if s_ < back: y, zz, t = .055, z-(back-s_), (back-s_)
        elif s_ < back+.14:
            a = (s_-back)/.14*math.pi; y, zz, t = .055*math.cos(a), z+.055*math.sin(a), 0.
        else: y, zz, t = -.055, z-(s_-back-.14), s_-back-.14
        q = min(1, t*1.6); fold = .055*math.sin(u*15+ph)*q+.025*math.sin(u*31+ph*2)*q
        sag = .025*math.sin(u*math.pi*3+ph)*min(1, t*2)
        return Vector((x+(u-.5)*w*(1-.06*q*math.sin(t*3+ph)), y+fold+(-1 if y < 0 else 1)*.02*q, zz-sag))
    b0, b1 = (back-.0)/L, (back+.14)/L
    nu = L3(10, 6, 3)
    eg_cloth(mb, f, [i/nu for i in range(nu+1)], [lambda u: b0, lambda u: b1, lambda u: .90, lambda u: .94], [col, col, col, hem, col], 9, top=z)


def ev_bamboo(mb, a, b, r, col='#A89A4E', node=.55):
    a, b = Vector(a), Vector(b); d = b-a
    es_tube(mb, [a, b], r, col, L3(10, 7, 5))
    for i in range(1, int(d.length/node)+1):
        p = a+d.normalized()*(i*node-.14)
        if C.lod < 2: es_tube(mb, [p-d.normalized()*.018, p, p+d.normalized()*.018], [r*1.02, r*1.22, r*1.02], '#7E7236', L3(10, 7, 0), caps=False)


def mountain_dye_rack(_):
    """Stenditoio di bambu' coi teli appena tinti (blu, rosso, giallo, arancio, verde acqua, viola) che asciugano al vento."""
    mb = MB(); S, R = el_rng('mountain_dye_rack')
    X, Z = 2.45, 2.42
    for x in (-X, .02, X):
        for sg in (-1, 1):                                                                         # cavalletti: due canne incrociate sotto la traversa
            ev_bamboo(mb, (x, sg*.48, -.08), (x, -sg*.09, Z+.30), .048)
        es_lash(mb, (x, 0, Z+.14), 'x', .085, .10, 4, .018)
        ev_bamboo(mb, (x, -.34, .72), (x, .34, .72), .028)
        for sg in (-1, 1): es_slate(mb, S, (x, sg*.50, .03), (.24, .22, .11), S.uniform(-20, 20))
    ev_bamboo(mb, (-X-.3, 0, Z), (X+.3, 0, Z), .045)
    cl = (('#2440C8', '#4A66E0', 1.34), ('#C4241C', '#E04830', 1.62), ('#F0A818', '#FFC840', 1.46), ('#E46A18', '#F48C30', 1.10), ('#22807A', '#38A496', 1.55), ('#6E3A9C', '#8E56BA', 1.72))
    x = -2.34
    for i, (col, hem, drop) in enumerate(cl):
        w = .66 if i % 2 else .72
        if i == 3: x += .10                                                                        # salta il cavalletto di mezzo
        ev_hung(mb, R, x+w/2, w, Z, drop, drop*R.uniform(.35, .6), col, hem, i*1.9)
        x += w+.07
    eg_bucket(mb, R, -1.9, .42, 0, .18, .28)
    eg_wicker(mb, (1.85, .40, 0), ((0, 0), (.24, .005), (.30, .18), (.32, .30)), n=L3(18, 12, 7), rims=((.32, .30, .024),))
    for k, col in enumerate(('#E6D8B8', '#2440C8', '#C4241C')):
        es_block(mb, R, (1.85+R.uniform(-.04, .04), .40, .26+k*.07), (.42, .34, .08), col, k*31, jit=.1, bev=.03, r=PLASTER, k=1.)
    es_grass(mb, R, [(-X, -.55), (-X, .52), (0, -.55), (.05, .55), (X, -.52), (X, .55), (-1.2, .2), (1.15, -.15), (-.7, -.1)], 1.0)
    return mb, [((x-.1, -.5, -.2), (x+.1, .5, Z)) for x in (-X, .02, X)]


def ev_soil(mb, R, rx, ry, col='#8A6440'):
    """Aiuola di terra smossa ai piedi dell'albero."""
    n = L3(18, 12, 8); vs = [Vector((0, 0, .075))]
    for q, z in ((.6, .06), (1., .006)):
        for i in range(n):
            a = 6.2832*i/n; k = q*(1+.18*n3((math.cos(a)*2, math.sin(a)*2, 4), 1.)); vs.append(Vector((math.cos(a)*rx*k, math.sin(a)*ry*k, z)))
    es_add(mb, vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, 1+n+i, 1+n+(i+1) % n, 1+(i+1) % n) for i in range(n)], col, ks=[1.05]+[1.0]*n+[.8]*n)


if "spray_crown" not in globals(): exec(compile(open(f"{HERE}/spray_crown.py").read(), "spray_crown.py", "exec"), globals())   # chiome di rametti dipinti


def ev_clusters(K, pads, n, bunches, out=.86, low=-.30, apart=.045, clear=0.):
    """n punti a grappoli sotto l'orlo delle nuvole, piu' fitti verso il fronte: i primi sono gli stessi a ogni livello."""
    P_ = []; i = 0
    while i < bunches:
        p, a, b, c = pads[i % len(pads)]; t = -1.57+K.uniform(-1.9, 1.9) if i % 4 else K.uniform(0, 6.28); q = Vector(p)+Vector((math.cos(t)*a*out, math.sin(t)*b*out, low*c))
        if clear and any(Vector(((q.x-o[0])/e, (q.y-o[1])/f, (q.z-o[2])/g)).length < clear for o, e, f, g in pads if o is not p): pads = pads[1:]+pads[:1]; continue   # dentro un'altra nuvola non si vede: si prova la prossima
        P_.append(q); i += 1
    return [P_[i % bunches]+Vector((K.gauss(0, 1), K.gauss(0, 1), K.uniform(-1.6, .4)))*apart*(1. if i >= bunches else .3) for i in range(n)]


def mountain_mulberry_tree(_):
    """Gelso capitozzato dei bachi: tronco basso e nodoso, polloni dritti, chioma tonda di foglie larghe, more e cesto di foglie colte."""
    mb = MB(); S, R = el_rng('mountain_mulberry_tree')
    ev_soil(mb, R, .85, .80)
    en_bark(mb, S, [(0, 0, -.08), (.04, 0, .28), (-.04, .01, .58), (.0, 0, .86)], [.27, .19, .18, .22], '#7A5C44', .12, 7, L3(12, 8, 4), L3(18, 11, 6), 1.2, .2)
    for i in range(5):
        a = 1.26*i+.5; d = Vector((math.cos(a), math.sin(a), 0))
        en_bark(mb, S, [d*.14+Vector((0, 0, .18)), d*.34+Vector((0, 0, .03)), d*.52+Vector((0, 0, -.04))], [.085, .06, .02], '#7A5C44', 0, 3, L3(6, 4, 2), L3(7, 5, 4), .5)
    tips = []
    for i in range(7):
        a = .9*i+.2; q = .0 if i == 6 else S.uniform(.55, .85); d = Vector((math.cos(a), math.sin(a), 0))
        e = d*q+Vector((0, 0, S.uniform(1.6, 1.9)+(.35 if i == 6 else 0))); b = Vector((0, 0, .84))+d*.14; m = b.lerp(e, .5)+d*.14
        es_tube(mb, [b, m, e], [.075, .048, .02], '#8E6E4E', L3(7, 5, 3), jit=.14, seed=i)
        es_dome(mb, b, .10, '#9A7856', d, L3(7, 5, 4), .8)
        tips.append(e)
    pads = [(e+Vector((0, 0, .06)), .48, .46, .34) for e in tips[:6]]+[(tips[6]+Vector((0, 0, .02)), .56, .54, .40), (Vector((.05, -.30, 1.55)), .42, .36, .28)]
    old = MB()                                                                                    # consuma i sorteggi della chioma di prima: cesto ed erba restano dov'erano
    for p, a, b, c in pads: en_pad(old, R, p, a, b, c, 190)
    spray_crown('mountain_mulberry_tree', 'vale_garden', FULL_VALE['orchard'], [(p, (a*1.17, b*1.17, c*1.18)) for p, a, b, c in pads], .40, 8.4, fit=.95)
    for i in range(en_k(170, 45, .5, .24)):                                                       # foglie a cuore che sporgono dalla chioma
        p, a, b, c = pads[i % len(pads)]; d = en_dir(R, -.25, .9)
        en_leaf(old, p+Vector((d.x*a*1.08, d.y*b*1.08, max(-.2, d.z)*c*1.08)), d+Vector((0, 0, .6)), R.uniform(.085, .12)*L3(1, 1.25, 1.6), R.choice(('#78C038', '#96D44A', '#5CA832')), R.uniform(.95, 1.2), R.uniform(0, 6.28), .82)
    K = random.Random(3107); at_ = ev_clusters(K, pads, 34, 14, 1.15, -.22, clear=1.12)
    for i in range(L3(34, 14, 0)):                                                                 # more a grappoli sotto l'orlo, soprattutto verso il fronte
        p, a, b, c = pads[i % len(pads)]; d = en_dir(R, -.45, .2)
        if d.y > .3: d.y = -d.y
        q = at_[i]
        col = R.choice(('#4A1650', '#5E1C58', '#96202E'))
        es_dome(mb, q, .030, col, (0, 0, -1), 5, 1.7); es_dome(mb, q, .030, col, (0, 0, 1), 5, .7)
    eg_wicker(mb, (.66, -.52, 0), ((0, 0), (.21, .005), (.27, .18), (.29, .30)), n=L3(18, 12, 7), rims=((.29, .30, .022),))
    for i in range(en_k(60, 20, .5, .3)):
        a, q = R.uniform(0, 6.28), R.random()**.5*.25
        en_leaf(mb, (.66+math.cos(a)*q, -.52+math.sin(a)*q, .28+.10*(1-q*3)+R.uniform(-.02, .03)), (R.gauss(0, .35), R.gauss(0, .35), 1), R.uniform(.07, .10), R.choice(EN_LEAF), 1.05, R.uniform(0, 6.28), .8)
    es_grass(mb, R, [(math.cos(a)*.85, math.sin(a)*.8) for a in (.2, 1.3, 2.4, 3.3, 4.2, 5.9)], 1.0)
    return mb, [((-.24, -.24, -.2), (.24, .24, 1.1), 'rot', 0)]


def ev_fruit(mb, R, p, r, col):
    with put(mb, p[0], p[1], p[2]):
        es_rev(mb, ((0, -r, .7), (r*.82, -r*.6, .85), (r, r*.15, 1.1), (r*.62, r*.78, 1.2), (0, r*.82, 1.0)), L3(8, 6, 4), col, smooth=True)
        if C.lod == 0: en_leaf(mb, (r*.5, 0, r*1.0), (0, -.4, 1), r*.9, '#4C9636', 1., R.uniform(0, 6.28))


def mountain_orchard_tree(_):
    """Albero da frutto potato a vaso: tre branche, chioma larga carica di frutti, puntello a forcella e frutti caduti."""
    mb = MB(); S, R = el_rng('mountain_orchard_tree')
    ev_soil(mb, R, 1.0, .92)
    en_bark(mb, S, [(0, 0, -.08), (-.05, 0, .35), (.04, 0, .72), (.0, 0, 1.05)], [.24, .15, .14, .15], '#765640', .1, 6, L3(12, 8, 4), L3(18, 11, 6), 1.6, .24)
    for i in range(5):
        a = 1.26*i+1.1; d = Vector((math.cos(a), math.sin(a), 0))
        en_bark(mb, S, [d*.11+Vector((0, 0, .2)), d*.32+Vector((0, 0, .03)), d*.54+Vector((0, 0, -.04))], [.08, .055, .018], '#765640', 0, 3, L3(6, 4, 2), L3(7, 5, 4), .5)
    for i, (m, e) in enumerate((((-.45, -.05, 1.45), (-.95, -.12, 2.02)), ((.42, -.1, 1.52), (.92, -.2, 2.10)), ((.05, .42, 1.55), (.1, .82, 2.14)), ((-.03, -.02, 1.6), (.05, -.05, 2.45)))):
        es_tube(mb, [(0, 0, .98), m, e], [.11, .07, .03], '#765640', L3(7, 5, 4), jit=.18, seed=i)
    pads = (((-.86, -.10, 2.10), .66, .60, .46), ((.86, -.18, 2.16), .68, .62, .48), ((.06, .66, 2.20), .70, .62, .50), ((.0, -.06, 2.60), .80, .74, .56), ((-.10, -.52, 2.08), .56, .46, .40))
    old = MB()                                                                                    # come nel gelso
    for p, a, b, c in pads: en_pad(old, R, p, a, b, c, round(540*a*b))
    spray_crown('mountain_orchard_tree', 'vale_garden', FULL_VALE['orchard'], [(p, (a*1.13, b*1.13, c*1.15)) for p, a, b, c in pads], .46, 6.3, fit=.96)
    K = random.Random(3109); at_ = ev_clusters(K, pads, 38, 12, .84, -.38, .070)
    for i in range(L3(38, 24, 12)):
        p, a, b, c = pads[i % 5]; d = en_dir(R, -.5, .55)
        if d.y > .2 and i % 3: d.y = -d.y
        ev_fruit(mb, R, at_[i], R.uniform(.062, .08)*L3(1, 1.1, 1.3), R.choice(('#F08018', '#F49A20', '#E86410', '#F4B030')))
    # puntello a forcella sotto la branca destra
    es_tube(mb, [(1.18, -.36, -.05), (.80, -.20, 1.66)], [.05, .042], '#A88458', L3(7, 5, 4))
    for q in (-1, 1): es_tube(mb, [(.80, -.20, 1.66), (.80+q*.13, -.20, 1.86)], [.038, .022], '#A88458', L3(6, 4, 3))
    es_lash(mb, (.81, -.20, 1.66), 'z', .05, .05, 3, .012)
    for x, y in ((-.55, -.42), (.3, -.62), (-.2, .55), (.62, .3)):
        ev_fruit(mb, R, (x, y, .11), .062, '#E87014')
    eg_wicker(mb, (-.72, -.62, 0), ((0, 0), (.20, .005), (.26, .16), (.28, .27)), n=L3(16, 11, 7), rims=((.28, .27, .022),))
    for i in range(L3(12, 9, 5)):
        a = 2.4*i; q = .05+.14*((i % 5)/4)
        ev_fruit(mb, R, (-.72+math.cos(a)*q, -.62+math.sin(a)*q, .26+.05*(i < 4)), .068, R.choice(('#F08018', '#F49A20')))
    es_grass(mb, R, [(math.cos(a)*1.02, math.sin(a)*.95) for a in (.1, 1.0, 2.1, 2.9, 4.1, 5.0, 5.7)], 1.05)
    return mb, [((-.2, -.2, -.2), (.2, .2, 1.3), 'rot', 0)]


def ev_log(mb, R, a, b, r):
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); n = L3(9, 7, 5)
    es_tube(mb, [a, b], r, '#7A5438', n, 1., False, False, jit=.14, seed=int(a.x*91+a.z*57))
    s_ = d.orthogonal().normalized(); t = d.cross(s_)
    for p, sg in ((a, -1), (b, 1)):
        es_add(mb, [p+(s_*math.cos(6.2832*i/n)+t*math.sin(6.2832*i/n))*r for i in range(n)], [tuple(range(n))[::sg]], R.choice(('#D8A868', '#C8955A', '#E4B878')), 1.0)


def ev_roof(mb, R, hx_, yh, zE, zR):
    """Tettoia a due falde d'ardesia concave con punte rialzate, tavole di bordo, travetti e colmo (leggera)."""
    fs = [gable_f(-hx_, hx_, sg*yh, zE, zR, .12, .18) for sg in (-1, 1)]
    for f in fs:
        roof_face(mb, R, f, 'slate', SLATE_, su=.78, sv=.64, T=.11)
        for u in (0, 1):
            es_tube(mb, [f(u, k/4)+Vector((0, 0, .02)) for k in range(5)], .06, ES_DARK, L3(6, 4, 3))
        es_tube(mb, [f(k/6, 0)+Vector((0, 0, -.06)) for k in range(7)], .05, ES_RED, L3(6, 4, 3))
    top = [Vector((lerp(-hx_-.04, hx_+.04, i/6), 0, zR+.12*(2*i/6-1)**2+.08)) for i in range(7)]
    es_tube(mb, top, .085, '#4A5468', L3(8, 6, 4))
    for p, sg in ((top[0], -1), (top[-1], 1)):
        es_block(mb, R, p+Vector((sg*.05, 0, .09)), (.17, .15, .19), ES_BRONZE, jit=.08, bev=.03 if C.lod == 0 else 0, r=PLASTER, k=1., ry=sg*28)


def mountain_bread_oven(_):
    """Forno del pane: cupola di mattoni su zoccolo di ardesia, bocca accesa e canna, sotto una tettoia d'ardesia su pali vermigli, con legna, pale e pani."""
    mb = MB(); S, R = el_rng('mountain_bread_oven')
    X, Y0, Y1, ZE, ZR = 1.72, -1.02, 1.12, 2.36, 3.22
    # tettoia
    for x in (-X, X):
        for y in (Y0, Y1):
            es_slate(mb, S, (x, y, .08), (.34, .34, .20), S.uniform(-8, 8))
            es_red(mb, R, (x, y, (ZE+.16)/2+.08), (.15, .15, ZE), long=2, chips=1)
            es_plate(mb, R, (x, y-.085, .34), (.19, .03, .16), rivets=((-.05, -.02, 0), (.05, -.02, 0)))
    for y in (Y0, Y1): es_red(mb, R, (0, y, ZE+.10), (2*X+.42, .13, .17), long=0)
    for x in (-X, X):
        es_red(mb, R, (x, (Y0+Y1)/2, ZE+.24), (.12, Y1-Y0+.34, .13), long=1, chips=2)
        es_wood(mb, R, (x, (Y0+Y1)/2, ZE+.52), (.11, .11, .48), ES_DARK, 2)
        for y in (Y0, Y1): es_beam2(mb, R, (x, y, ZE-.42), (x-(.36 if x > 0 else -.36), y, ZE+.02), .07, .08, ES_RED)
    with put(mb, 0, .05, 0):
        ev_roof(mb, R, 2.02, 1.46, ZE+.16, ZR+.10)
    # zoccolo e lastra
    for c, z in enumerate((.13, .39, .62)):
        for i in range(4):
            x = -.78+i*.52+(.06 if c == 1 else 0)
            es_slate(mb, S, (x, -.50+.02*(c % 2), z), (.50, .28, .25 if c < 2 else .21), S.uniform(-2, 2), jit=.07)
            es_slate(mb, S, (x, .84, z), (.50, .26, .25 if c < 2 else .21), S.uniform(-2, 2), jit=.07, bev=0)
        for j in range(3):
            for x in (-.93, .93): es_slate(mb, S, (x, -.20+j*.38, z), (.24, .37, .25 if c < 2 else .21), S.uniform(-2, 2), jit=.07, bev=0)
    es_block(mb, S, (0, .17, .35), (1.7, 1.15, .68), '#4A4038', 0, 0, 0)
    for x in (-.54, .54): es_block(mb, S, (x, .17, .78), (1.10, 1.56, .12), '#6E7688', 0, .03, .025, r=S_PAINT[2], k=1.)
    # cupola
    cy, z0, Rd, Hd = .24, .83, .84, .92
    with put(mb, 0, cy, z0):
        es_rev(mb, [(Rd*.95*math.cos(a), Hd*.97*math.sin(a), .75) for a in (0, .5, 1.0, 1.35, 1.571)], L3(14, 12, 9), '#8E5A40', smooth=True)
    rows = 7
    for j in range(rows):
        a = (j+.5)/rows*1.40; rr, z = Rd*math.cos(a), z0+Hd*math.sin(a); n = max(5, int(6.2832*rr/L3(.36, .44, .55)))
        for i in range(n):
            t = 6.2832*(i+.5*(j % 2))/n; x, y = math.cos(t)*rr, cy+math.sin(t)*rr
            if y < cy-.45 and abs(x) < .40 and z < z0+.58: continue
            es_block(mb, R, (x, y, z), (.10, 6.2832*rr/n*.95, Hd*1.40/rows*1.04), R.choice(('#D8825A', '#C87048', '#E09468', '#BA6444', '#D49070')), math.degrees(t), .08, 0, PLASTER, R.uniform(.92, 1.12), ry=-math.degrees(math.atan2(math.sin(a)*Rd, math.cos(a)*Hd)))
    es_rev_cap = ((.24, z0+Hd-.05, .9), (.22, z0+Hd+.04, 1.1), (0, z0+Hd+.06, 1.0))
    with put(mb, 0, cy, 0): es_rev(mb, es_rev_cap, L3(12, 9, 6), '#B86A48')
    # bocca accesa ad arco
    yf = cy-Rd-.02
    es_block(mb, R, (0, yf+.17, z0+.24), (.60, .30, .50), '#201412', jit=0, bev=0, r=S_PAINT[0], k=.6)
    es_glow(mb, [(x, yf+.015, z0+z) for x, z in ((-.25, .03), (.25, .03), (.24, .25), (.16, .39), (0, .45), (-.16, .39), (-.24, .25))], [tuple(range(7))], [.5, .5, .4, .2, .1, .2, .4], [(1., .55, .2)]*7)
    es_flame(mb, R, (0, yf-.03, z0+.04), .30, .13, 3)
    for i in range(9):
        a = math.pi*(i+.5)/9; es_block(mb, R, (-math.cos(a)*.34, yf-.03, z0+.20+math.sin(a)*.33), (.14, .22, .15), '#A85438' if i % 2 else '#C46C48', ry=math.degrees(a)-90, jit=.05, r=S_PAINT[2], k=1.)
    for sg in (-1, 1):
        for z in (z0+.06, z0+.17): es_block(mb, R, (sg*.34, yf-.03, z), (.14, .22, .11), '#A85438', jit=.05, r=S_PAINT[2], k=.95)
    es_slate(mb, R, (0, yf-.08, z0+.012), (.86, .34, .07), 0, jit=.03)
    # canna fumaria oltre il tetto
    for k in range(7):
        z = 1.62+k*.34
        es_block(mb, R, (.0, .78, z), (.36-.006*k, .36-.006*k, .35), '#B46A48' if k % 2 else '#C47C56', (k % 2)*3, .04, 0, PLASTER, 1.)
    es_slate(mb, R, (0, .78, 3.88), (.52, .52, .09), 0, jit=.03)
    for sx in (-1, 1):
        for sy in (-1, 1): es_block(mb, R, (sx*.15, .78+sy*.15, 3.98), (.07, .07, .12), '#5A6478', jit=0, bev=0)
    es_slate(mb, R, (0, .78, 4.06), (.48, .48, .07), 0, jit=.03)
    # legnaia sotto la tettoia, a sinistra
    for row, (z, n) in enumerate(((.085, 4), (.23, 3), (.375, 2))):
        for i in range(n):
            x = -1.52+row*.075+i*.155
            ev_log(mb, R, (x, -.45+R.uniform(-.06, .06), z), (x+R.uniform(-.02, .02), .55+R.uniform(-.06, .06), z), R.uniform(.066, .082))
    # pala da forno appoggiata
    es_tube(mb, [(-.98, -1.0, .04), (-.80, -.56, 1.62)], .024, '#A87C4C', L3(6, 4, 3))
    es_block(mb, R, (-.78, -.51, 1.80), (.30, .035, .38), '#C49A62', 0, .04, .015, W_PAINT[1], 1., rx=-22)
    # tavolo del pane a destra
    for x in (1.14, 1.56):
        for y in (-.80, .10): es_wood(mb, R, (x, y, .38), (.07, .07, .76), '#7E5432', 2)
    for z in (.30, .78): es_wood(mb, R, (1.35, -.35, z), (.62, 1.12, .06), '#A87848', 1)
    for i, (x, y) in enumerate(((1.23, -.76), (1.46, -.62), (1.25, -.42), (1.46, -.26), (1.24, -.08), (1.44, .07))):
        with put(mb, x, y, .81, R.uniform(0, 180)):
            es_rev(mb, ((0, 0, .8), (.095, .005, .85), (.11, .05, 1.0), (.07, .095, 1.2), (0, .108, 1.25)), L3(10, 8, 5), R.choice(('#E0A050', '#D08C3C', '#ECB868')), smooth=True, sx=1.2, sy=.85)
            if C.lod == 0:
                for q in (-.04, .04): es_bar(mb, (q-.02, -.045, .103), (q+.02, .045, .103), .014, .014, '#F6DCA0')
    ev_basket(mb, (1.35, -.45, .33), .20, .22)
    ev_basket(mb, (1.35, -.02, .33), .18, .20, '#C49C58')
    es_cloth(mb, R, [(1.67, -.50, .80), (1.69, -.50, .60), (1.69, -.49, .40)], .30, EG_CREAM, top=.80, across=(0, 1, 0))
    # sacco di farina
    with put(mb, .78, -.86, 0):
        es_rev(mb, ((0, 0, .7), (.17, .01, .8), (.21, .16, 1.0), (.16, .36, 1.1), (.07, .43, .9), (.11, .50, 1.1), (0, .49, .7)), L3(12, 10, 6), '#D8C49C', smooth=True)
        es_ring(mb, (0, 0, .43), .078, .016, EG_ROPE, 'z', L3(10, 8, 6))
    es_grass(mb, R, [(-1.1, -1.15)], 1.0)
    posts = [((x-.09, y-.09, -.2), (x+.09, y+.09, ZE)) for x in (-X, X) for y in (Y0, Y1)]
    return mb, posts+[((-1.05, -.68, -.2), (1.05, .98, 1.75)), ((-1.62, -.52, -.2), (-.92, .62, .48)), ((1.04, -.92, -.2), (1.66, .21, .9))]


def ev_edge(a, rx, ry):
    """Punto del bordo irregolare dello stagno all'angolo a."""
    k = 1+.11*math.sin(3*a+.7)+.07*math.sin(5*a+2.1)
    return Vector((math.cos(a)*rx*k, math.sin(a)*ry*k, 0))


def ev_lily(mb, R, x, y, r, flower=None):
    a = R.uniform(0, 6.28); z = .058+R.uniform(0, .008)
    ev_disc(mb, (x, y, z), r, r*.92, R.choice(('#4E9438', '#66AC40', '#3E7E34', '#7CB846')), L3(16, 10, 6), 1., a, .22)
    if C.lod == 0:
        for i in range(5):
            t = a+.9+i*1.1; es_bar(mb, (x, y, z+.002), (x+math.cos(t)*r*.8, y+math.sin(t)*r*.74, z+.002), .006, .008, '#9CC860')
    if flower:
        for q, h, n in ((1.0, .035, 0), (.62, .075, 1)):
            en_flower(mb, R, (x+.01*n, y, z+h), (0, -.12, 1), r*.62*q*L3(1, 1.1, 1.3), flower if not n else '#FFF0F2', full=True)


def mountain_pond_jetty(_):
    """Stagno con bordo di pietre, pontile di assi con parapetto vermiglio e lanterna, ninfee, fiori di loto e canne."""
    mb = MB(); S, R = el_rng('mountain_pond_jetty')
    RX, RY, cy = 2.75, 2.15, .35
    n = L3(44, 28, 16); nv = L3(7, 4, 2)
    water_sheet(mb, lambda u, v: Vector((0, cy, .045))+ev_edge(6.2832*u, RX, RY)*max(.02, v), n, nv, 5, 0., True)
    # pietre di riva
    N = L3(34, 28, 20)
    for i in range(N):
        a = 6.2832*(i+S.uniform(-.2, .2))/N; p = ev_edge(a, RX+.08, RY+.08)+Vector((0, cy, 0))
        if abs(p.x) < .72 and p.y < cy: continue
        q = S.uniform(.31, .50)
        t = math.degrees(math.atan2(math.cos(a)*RY, -math.sin(a)*RX))
        es_block(mb, S, (p.x, p.y, .04+S.uniform(-.02, .03)), (q*1.15, q*.75, S.uniform(.13, .24)), S.choice(('#8C8C94', '#7A7E8C', '#9C988E', '#A8A498')), t+S.uniform(-15, 15), .2, None if i % 2 else 0, S_PAINT[2], S.uniform(.9, 1.1))
        if i % 4 == 0: es_moss(mb, R, (p.x+S.uniform(-.08, .08), p.y, .13), S.uniform(.09, .15)) if i % 8 == 0 else None
        if i % 4 == 1:
            o = ev_edge(a, RX+.33, RY+.33)+Vector((0, cy, 0)); es_grass(mb, R, [(o.x, o.y)], 1.2)
    # pontile: rampa bassa dalla riva, poi il tavolato con la testa piu' larga
    y0, y1, Z = -2.75, .25, .28
    for x in (-.52, .52):
        es_wood(mb, R, (x, (y0+.5+y1)/2, Z-.12), (.12, y1-y0-.5, .11), '#6E4A32', 1)
        for y in (-2.1, -1.35, -.6, .15):
            es_wood(mb, R, (x*1.16, y, .14), (.13, .13, .36), '#7E5432', 2)
    y = y0+.55; i = 0
    while y < y1+.01:
        hw = .72 if y < -.55 else .95
        es_wood(mb, R, (R.uniform(-.03, .03), y, Z-.035+R.uniform(-.006, .006)), (hw*2, .19, .065), R.choice(('#A87C50', '#96683E', '#B48A5C')), 0, R.uniform(-1.2, 1.2))
        y += .205; i += 1
    for k in range(3):
        es_wood(mb, R, (0, y0+.07+k*.19, .05+k*.07), (1.40, .18, .06), '#96683E', 0)
    # parapetto vermiglio sulla testa del pontile
    pts = ((-.89, -.45), (-.89, y1+.05), (.89, y1+.05), (.89, -.45))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        for z in (Z+.30, Z+.54): es_beam2(mb, R, (ax, ay, z), (bx, by, z), .055, .06, ES_RED)
        d = Vector((bx-ax, by-ay, 0))
        for j in range(1, int(d.length/.28)):
            p = Vector((ax, ay, Z))+d*j/int(d.length/.28)
            es_bar(mb, p, p+Vector((0, 0, .54)), .035, .035, ES_RED)
    for x, y in pts:
        es_red(mb, R, (x, y, (Z+.66)/2), (.11, .11, Z+.66), long=2, chips=2)
        es_dome(mb, (x, y, Z+.66), .065, ES_BRASS, (0, 0, 1), L3(8, 6, 4), 1.2)
    es_red(mb, R, (.89, y1+.05, 1.30), (.09, .09, .72), long=2, chips=2)
    es_beam2(mb, R, (.89, y1+.05, 1.62), (.54, y1+.05, 1.62), .06, .06, ES_RED)
    es_rope(mb, [(.58, y1+.05, 1.60), (.58, y1+.05, 1.50)], .01)
    es_paper_lantern(mb, R, (.58, y1+.05, 1.34), .14, 0)
    # ceste dei pesci sul pontile
    ev_basket(mb, (-.62, -.02, Z), .19, .24)
    ev_basket(mb, (-.30, .10, Z), .13, .17, '#C49C58')
    # ninfee e loto
    pads = ((-1.55, .2, .27, '#F080A8'), (-1.95, .55, .20, None), (-1.30, .66, .17, None), (-1.75, -.25, .15, None), (-.55, 1.35, .25, None), (-.10, 1.62, .19, '#F4A0BC'), (.35, 1.30, .15, None),
            (1.45, .75, .29, '#E86894'), (1.85, .35, .18, None), (1.20, 1.25, .17, None), (1.75, -.55, .22, None), (1.40, -.85, .15, '#FFF4F0'), (-1.25, -.85, .19, None), (-.95, 1.0, .12, None), (2.1, .9, .12, None))
    for x, y, r, fl in pads: ev_lily(mb, R, x, y+.1, r, fl)
    # canne e foglie lunghe a gruppi sulla riva di fondo e ai lati
    for k, (a, h) in enumerate(((2.35, 1.05), (1.95, .85), (.65, 1.1), (3.45, .7), (5.75, .75), (1.25, .6))):
        p = ev_edge(a, RX-.18, RY-.18)+Vector((0, cy, 0))
        for i in range(en_k(15, 9, .55, .3)):
            en_reed(mb, R, (p.x+R.gauss(0, .11), p.y+R.gauss(0, .09), -.02), R.uniform(0, 6.28), h*R.uniform(.6, 1.15), R.uniform(.08, .36), R.uniform(.03, .048)*L3(1, 1.6, 2.6), R.choice(('#7CB038', '#98C444', '#5E9434')))
        if k < 3:
            for i in range(L3(5, 3, 2)):
                x, y = p.x+R.gauss(0, .1), p.y+R.gauss(0, .08); z = h*R.uniform(.9, 1.2)
                es_tube(mb, [(x, y, 0), (x+R.uniform(-.06, .06), y, z)], .009, '#8A9A48', L3(4, 3, 3), caps=False)
                es_tube(mb, [(x, y, z*.82), (x, y, z*.84), (x, y, z*.98), (x, y, z)], [.01, .027, .027, .008], '#7A4A28', L3(7, 5, 4))
    es_grass(mb, R, [(-.95, -2.7), (.95, -2.65), (-.9, -2.1), (.92, -2.0)], 1.1)
    boxes = [((-.72, y0, -.2), (.72, y0+.55, Z), .02, Z), ((-.72, y0+.55, -.2), (.72, -.55, Z)), ((-.95, -.55, -.2), (.95, y1+.1, Z)),
             ((-.95, -.45, Z), (-.83, y1+.1, Z+.6)), ((.83, -.45, Z), (.95, y1+.1, Z+.6)), ((-.95, y1, Z), (.95, y1+.11, Z+.6))]
    return mb, boxes


EIGHT_LOWER = {f.__name__: f for f in (mountain_dye_vats, mountain_dye_rack, mountain_mulberry_tree, mountain_orchard_tree, mountain_bread_oven, mountain_pond_jetty)}
