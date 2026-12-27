"""Eight Vales, negozi (tavola approvata eight-vales-dettagli-1-negozi): banco del cibo, bottega delle stoffe, bottega del cestaio.
La mescita del te' della stessa tavola esiste gia' (mountain_tea_kitchen, eight_retreat.py) e non si rifa'.
Fronte verso -Y, origine al centro a terra, metri. Nomi interni col prefisso ef_; riusa es_, eg_, el_, er_ ed em_."""
EF_BAMBOO = ('#C9A458', '#B8924A', '#D4B468', '#A8823E')
EF_WICKER = ('#C99A55', '#B5853F', '#D9AE66')
EF_SILK = ('#2E8E9A', '#3F8E70', '#C0381E', '#E07A24', '#E8B83A', '#3D5178', '#7A3A72', '#C85A7A', '#E6D8B8')
EF_PURPLE, EF_INDIGO, EF_H = '#9A52B8', '#4C66C0', .16                                              # EF_H = quota del basamento
# ---------- primitive
def ef_base(mb, S, X, Y, soil=False):
    """Zoccolo basso di lastroni (o terra battuta); restituisce la collisione con gli scivoli sul bordo."""
    h = EF_H
    if soil:
        el_surface(mb, S, -X, X, -Y, Y, h-.02, '#9A744A', 10, 8, .025)
        for a, b in (((-X, -Y), (X, -Y)), ((X, -Y), (X, Y)), ((X, Y), (-X, Y)), ((-X, Y), (-X, -Y))):
            es_bar(mb, (*a, h/2-.02), (*b, h/2-.02), h-.02, .05, '#7A5836')
    else:
        el_core(mb, (0, 0, (h-.09)/2), (2*X-.2, 2*Y-.2, h-.09))
        el_flags(mb, S, -X, X, -Y, Y, h, .72, 1., h-.02, cheap=True)
    return [((-X, -Y, -.3), (X, Y, h)), ((-X, -Y-.35, -.3), (X, -Y, 0), 0., h), ((-X, Y, -.3), (X, Y+.35, 0), h, 0.),
            ((-X-.35, -Y, -.3), (-X, Y, 0), 0., h, 'x'), ((X, -Y, -.3), (X+.35, Y, 0), h, 0., 'x')]
def ef_posts(mb, R, S, X, y0, y1, top):
    """Quattro pali rossi su plinti, travi di gronda e saette."""
    for x in (-X, X):
        for y in (y0, y1): er_post(mb, R, S, x, y, EF_H, top-EF_H, .17)
        es_wood(mb, R, (x, (y0+y1)/2, top-.05), (.14, y1-y0+.45, .15), ER_WOOD, 1)
    for y in (y0, y1):
        es_wood(mb, R, (0, y, top+.03), (2*X+.55, .14, .16), ER_WOOD, 0)
        for x in (-X, X): em_beam(mb, R, (x, y, top-.55), (x-math.copysign(.45, x), y, top-.04), .09, .08, ES_RED)
    return [((x-.11, y-.11, EF_H), (x+.11, y+.11, top)) for x in (-X, X) for y in (y0, y1)]
def ef_counter(mb, R, x, y, w, d, h=.92):
    """Bancone di assi verticali con piano sporgente, fra quota del basamento e h."""
    z = EF_H; long = w >= d
    es_block(mb, R, (x, y, z+(h-.1)/2), (w-.12, d-.12, h-.1), '#6E4A30', jit=0, bev=0, r=W_PAINT[1], k=.85)
    n = max(2, round((w if long else d)/L3(.37, .46, 1.)))
    for i in range(n):
        q = (i+.5)/n-.5
        for sg in (-1, 1):
            if long: em_wood(mb, R, (x+q*(w-.1), y+sg*(d/2-.055), z+(h-.1)/2), ((w-.1)/n-.014, .035, h-.11), R.choice(EM_WOOD), 2)
            else: em_wood(mb, R, (x+sg*(w/2-.055), y+q*(d-.1), z+(h-.1)/2), (.035, (d-.1)/n-.014, h-.11), R.choice(EM_WOOD), 2)
    es_wood(mb, R, (x, y, z+h-.04), (w+.04, d+.04, .09), '#A67648', 0 if long else 1)
    return ((x-w/2, y-d/2, z), (x+w/2, y+d/2, z+h))
def ef_shelves(mb, R, x0, x1, y, zs):
    for z in zs: em_wood(mb, R, ((x0+x1)/2, y, z), (x1-x0, .34, .055), ER_WOOD, 0)
    for x in (x0, (x0+x1)/2, x1): em_wood(mb, R, (x, y+.03, (EF_H+zs[-1]+.3)/2), (.08, .30, zs[-1]+.3-EF_H), ER_DARK, 2)
    em_wood(mb, R, ((x0+x1)/2, y+.19, (EF_H+zs[-1]+.3)/2), (x1-x0, .04, zs[-1]+.3-EF_H), '#6E4A30', 0)
def ef_jar(mb, x, y, z, r, h, col, cap):
    n = L3(6, 5, 4)
    es_rev_at(mb, x, y, z, ((r*.7, 0, .7), (r, h*.45, 1.), (r*.6, h*.86, 1.1), (r*.62, h*.9, .8)), n, col, True)
    es_rev_at(mb, x, y, z, ((r*.68, h*.86, .9), (r*.3, h*1.02, 1.15), (0, h*1.03, 1.1)), n, cap, True)
def ef_pole(mb, a, b, r, col, knots=True):
    """Canna di bambu' con i nodi; le teste chiare."""
    a, b = Vector(a), Vector(b); thin = r <= .046; n = 4 if thin else L3(6, 5, 3); d = b-a
    pts, rad = [a], [r]
    if knots and not thin and C.lod == 0:
        m = max(1, int(d.length/.9))
        for i in range(1, m+1):
            q = i/(m+1); e = .018/d.length
            pts += [a+d*(q-e), a+d*q, a+d*(q+e)]; rad += [r, r*1.22, r]
    pts.append(b); rad.append(r*.94)
    es_tube(mb, pts, rad, col, n, smooth=False, r=W_PAINT[1])
def ef_basket(mb, x, y, z, r, h, col, rz=0., handle=False):
    """Cesto intrecciato: pancia, bocca scura e orlo."""
    n = L3(8, 7, 6)
    with put(mb, x, y, z, rz):
        es_rev(mb, ((r*.72, 0, .7), (r*.98, h*.3, .95), (r*1.06, h*.62, 1.1), (r*.9, h, 1.2), (r*.78, h*.94, .6), (0, h*.72, .5)), n, col, r=WICK)
        for zz, rr in ((h*.98, .91),):
            es_rev(mb, ((r*rr+.004, zz-.022, .75), (r*rr+.022, zz, 1.1), (r*rr+.004, zz+.022, .9)), n, '#8A6230', r=WICK)
        if handle and C.lod < 2: es_tube(mb, [(r*.86*math.cos(q), 0, h+r*.85*math.sin(q)) for q in [math.pi*i/6 for i in range(7)]], .022, '#8A6230', L3(5, 4, 3))
def ef_cone(mb, x, y, z, r, h, col='#C9A060', rx=0., ry=0.):
    """Cappello conico di paglia, a corone."""
    n = L3(10, 8, 7)
    with put(mb, x, y, z, 0, rx, ry):
        es_rev(mb, ((r, 0, .75), (r*.99, h*.06, 1.15), (r*.66, h*.36, .8), (r*.64, h*.40, 1.1), (r*.32, h*.70, .8), (r*.30, h*.74, 1.1), (r*.05, h, 1.05), (0, h*1.02, 1.)), n, col, r=WICK)
        es_rev(mb, ((0, h*.45, .45), (r*.97, .004, .6)), n, '#8A6838', r=WICK)
def ef_disc(mb, x, y, z, r, col='#C49A55'):
    """Vassoio tondo di vimini."""
    es_rev_at(mb, x, y, z, ((r*.94, 0, .7), (r, .07, 1.15), (r*.86, .072, .8), (r*.84, .03, .65), (r*.45, .033, 1.0), (r*.42, .034, .7), (0, .035, .95)), L3(9, 8, 7), col)
def ef_greens(mb, R, x, y, z, k, L=.55, rz=0.):
    """Mazzo di cipollotti distesi."""
    with put(mb, x, y, z, rz):
        for _ in range(L3(k, k*2//3, k//3)):
            a, b, c = R.uniform(-.16, .16), R.uniform(0, .09), R.uniform(-.06, .06)
            es_tube(mb, [(-L/2, a*.6, b), (-L*.18, a*.7, b+.02)], .022, '#E8E6C8', 3, smooth=False, caps=False)
            es_tube(mb, [(-L*.18, a*.7, b+.02), (L*.12, a, b+.04), (L/2, a+c, b+.02+R.uniform(0, .09))], [.022, .019, .004], R.choice(('#4E8A34', '#6AA442', '#3E7430')), 3, smooth=False, caps=False)
def ef_silk(mb, x, y, z, w, front, back_, col):
    """Seta distesa sul banco: dal piano scavalca il bordo y e ricade davanti."""
    prof = ((back_, 0), (.12, .012), (0, .016), (-.035, -.01), (-.045, -front*.5), (-.06, -front))
    f = lambda u, v: Vector((x+(u-.5)*w*(1+.06*(v > .75)), y+prof[round(v*5)][0], z+prof[round(v*5)][1]))
    eg_cloth(mb, f, [0, 1], [], [col], 5 if not C.lod else 3, top=z, weight=lambda u, v: max(0, z-f(u, v).z)*.2)
def ef_roof_gable_end(mb, R, x, hy, z0, z1):
    """Timpano di travi in testa al tetto (piano x costante)."""
    em_beam_y = lambda a, b: es_beam2(mb, R, a, b, .10, .10, ES_RED)
    with put(mb, x, 0, 0, 90):
        es_add(mb, [(-hy+.15, .02, z0+.08), (hy-.15, .02, z0+.08), (0, .02, z1-.14)], [(0, 1, 2)], '#86603E', .9)
        em_beam_y((-hy, -.02, z0+.04), (0, -.02, z1-.05)); em_beam_y((hy, -.02, z0+.04), (0, -.02, z1-.05))
        em_wood(mb, R, (0, -.03, (z0+z1)/2-.05), (.11, .08, z1-z0-.1), ES_RED, 2)
# ---------- pezzi
@er_slate
def mountain_food_stall(_):
    """Banco del cibo: tetto d'ardesia a due falde, tenda a righe, vaporiere, wok sul fuoco, scaffale di barattoli e verdure."""
    mb = MB(); S, R = el_rng('mountain_food_stall'); H = EF_H
    X, Y = 2.3, 1.95; px, y0, y1, top = 1.95, -1.25, 1.55, 2.72
    col = ef_base(mb, S, X, Y)
    col += ef_posts(mb, R, S, px, y0, y1, top)
    er_gable(mb, R, 2.22, 1.92, top+.02, top+1.12, 8, 4)
    for x in (-px, px): ef_roof_gable_end(mb, R, x, 1.5, top+.08, top+.92)
    for sg in (-1, 1): ef_pole(mb, (-2.45, sg*1.9, top+.04), (2.45, sg*1.9, top+.04), .05, EF_BAMBOO[1])
    # bancone: fronte e fianco destro
    col.append(ef_counter(mb, R, -.02, -1.22, 4.1, .66, .86))
    col.append(ef_counter(mb, R, 1.72, .12, .62, 2.02, .86))
    zt = H+.86
    # vaporiere
    for bx, by, r, k in ((-1.45, -1.2, .37, 3), (-.72, -1.02, .29, 3)):
        for i in range(k):
            z = zt+i*.15
            es_rev_at(mb, bx, by, z, ((r, 0, .75), (r+.012, .135, 1.05), (r*.93, .148, .7), (0, .146, .6)), L3(10, 9, 7), ('#E2B868', '#D6A956', '#EAC274')[i])
            es_rev_at(mb, bx, by, z, ((r+.006, .012, .9), (r+.024, .03, 1.1), (r+.008, .048, .8)), L3(10, 9, 7), '#A8742E')
        es_rev_at(mb, bx, by, zt+k*.15, ((r+.01, 0, .9), (r*.7, .07, 1.15), (r*.66, .066, .8), (0, .11, 1.1)), L3(10, 9, 7), '#E0B564')
    # focolare e wok
    el_core(mb, (.72, -.28, H+.34), (.95, .80, .68))
    for i in range(3):
        for j in range(2): es_slate(mb, R, (.40+i*.32, -.70, H+.16+j*.32), (.30, .12, .30), jit=.08, bev=.02)
    es_block(mb, R, (.72, -.28, H+.73), (1.05, .90, .10), '#6A707E', bev=.02)
    es_glow(mb, [(.95+dx, -.775, H+dz) for dx, dz in ((-.2, .06), (.2, .06), (.15, .28), (0, .36), (-.15, .28))], [(0, 1, 2, 3, 4)], [.35, .35, .6, .85, .6], [(1., .55, .2)]*5)
    er_tiny(es_flame, mb, R, (.95, -.78, H+.08), .26, .12)
    col.append(((.2, -.75, H), (1.24, .17, H+.78)))
    es_ring(mb, (1.02, -1.18, zt+.04), .22, .035, '#3A3A42', 'z', L3(10, 9, 7))
    er_tiny(es_flame, mb, R, (1.02, -1.18, zt), .13, .15)
    es_rev_at(mb, 1.02, -1.18, zt+.07, ((0, 0, .6), (.22, .02, .8), (.38, .13, 1.0), (.42, .19, 1.3), (.37, .18, .7), (.20, .07, .55), (0, .055, .6)), L3(10, 9, 7), '#3E3C46')
    es_tube(mb, [(1.38, -1.18, zt+.24), (1.66, -1.24, zt+.30)], .028, '#5A4232', L3(6, 4, 3))
    er_tiny(eg_kettle, mb, R, (.72, -.22, H+.78), .24, '#4A4C56', '#3A3A42')
    # ciotole e barattolo sul banco
    for x, y, r in ((-.28, -1.42, .09), (-.05, -1.46, .08), (1.6, -1.42, .09), (1.86, -1.40, .085), (.30, -1.30, .19)):
        es_rev_at(mb, x, y, zt, ((r*.6, 0, .7), (r, r*.6, 1.1), (r*.86, r*.62, 1.25), (0, r*.3, .65)), L3(7, 6, 5), '#D8CFB8')
    for i in range(L3(9, 5, 0)):
        es_tube(mb, [(.30+R.uniform(-.13, .13), -1.30+R.uniform(-.1, .1), zt+.08), (.30+R.uniform(-.13, .13), -1.30+R.uniform(-.1, .1), zt+.11)], .012, '#F0DCA0', 3, smooth=False)
    for sg in (-1, 1): es_bar(mb, (.2, -1.3+sg*.03, zt+.12), (.6, -1.34+sg*.05, zt+.2), .014, .014, '#A8542E')
    ef_jar(mb, -.55, -1.42, zt, .11, .32, '#8FB89A', '#C9A24A')
    # verdure: cassetta bassa sul banco a destra
    em_wood(mb, R, (1.72, -.55, zt+.05), (.62, .58, .09), '#A8784A', 0)
    ef_greens(mb, R, 1.72, -.55, zt+.11, 13, .74, 24)
    # scaffale sul fondo
    ef_shelves(mb, R, -.1, 1.82, 1.34, (H+1.05, H+1.50, H+1.95))
    col.append(((-.14, 1.17, H), (1.86, 1.55, H+2.2)))
    glz = ('#4E9478', '#D8D2C0', '#B5452A', '#475F96', '#C9A24A')
    for j, z in enumerate((H+1.08, H+1.53, H+1.98)):
        for i, x in enumerate((.08, .34, .60, 1.00, 1.28, 1.58)):
            if (i+2*j) % 6 != 3 and (i+j) % 4 != 1: ef_jar(mb, x, 1.30, z, .085+.015*((i+j) % 2), .22+.05*((i*3+j) % 3), glz[(i+2*j) % 5], glz[(i+j+1) % 5])
    # pentolone su stufa, dietro
    es_block(mb, R, (-.85, .95, H+.45), (.85, .7, .9), '#5E687C', bev=.04)
    es_rev_at(mb, -.85, .95, H+.9, ((.22, 0, .7), (.33, .14, 1.0), (.30, .34, 1.15), (.26, .36, .7), (.1, .44, 1.1), (0, .45, 1.)), L3(12, 9, 6), '#4A4C56')
    col.append(((-1.3, .6, H), (-.4, 1.3, H+1.35)))
    # mazzi appesi a sinistra
    ef_pole(mb, (-px, -.9, top-.22), (-.7, -1.2, top-.18), .035, EF_BAMBOO[0])
    for x, y, k in ((-1.62, -.98, 0), (-1.34, -1.05, 1), (-1.05, -1.12, 0)):
        es_rope(mb, [(x, y, top-.2), (x, y, top-.38)], .012)
        es_rev_at(mb, x, y, top-.86, ((0, 0, .8), (.10+.02*k, .06, 1.), (.09, .2, 1.1), (.035, .4, .9), (.05, .46, .8), (0, .5, 1.)), L3(9, 7, 5), '#D9C08A')
    # tenda a righe rosse e crema
    def aw(u, v): return Vector((lerp(-.45, 2.40, u), lerp(-1.28, -2.38, v), lerp(top+.20, top-.42, v)-.06*math.sin(math.pi*v)*(.7+.3*math.sin(u*14))))
    stripe = lambda u: '#C0402A' if int(u*9) % 2 == 0 else '#EBDDBC'
    us = [i/18 for i in range(19)] if not C.lod else [i/9 for i in range(10)]
    eg_cloth(mb, aw, us, [], [stripe], 7, weight=lambda u, v: v*.16)
    def val(u, v): return aw(u, 1)+Vector((0, -.012*v, -v*(.12+.08*abs(math.sin(u*math.pi*9)))))
    eg_cloth(mb, val, us, [], [stripe], 2, weight=lambda u, v: .16+v*.12)
    ef_pole(mb, (-.55, -2.38, top-.44), (2.52, -2.38, top-.44), .045, EF_BAMBOO[2])
    for x in (-.40, 2.34): em_beam(mb, R, (x, -1.28, top-.12), (x, -2.36, top-.45), .06, .06, EM_DARK)
    # lanterna, sgabello, ceste davanti
    em_beam(mb, R, (-px, y0, top+.02), (-2.34, -1.55, top+.02), .07, .07, EM_DARK); er_lamp(mb, R, -2.34, -1.55, top, 1.15)
    er_stool(mb, R, -.55, -1.78, H)
    ef_basket(mb, -1.92, -1.66, H, .25, .30, EF_WICKER[0]); er_bush(mb, R, (-1.92, -1.66, H+.2), .42, 13)
    em_wood(mb, R, (-1.28, -1.72, H+.13), (.62, .40, .26), '#8A5E38', 0); ef_greens(mb, R, -1.28, -1.72, H+.28, 7, .58)
    ef_basket(mb, 1.72, .72, zt, .24, .17, EF_WICKER[1]); ef_greens(mb, R, 1.72, .72, zt+.14, 6, .40, 70)
    el_moss(mb, R, [(x, -Y, R.uniform(.05, .13)) for x in (-1.7, -.2, .9, 2.0)], (.07, .12))
    es_grass(mb, R, [(-X-.05, -1.4), (-X-.08, .5), (X+.05, -1.0), (X+.06, .9), (-.9, -Y-.07), (1.35, -Y-.08), (1.9, -Y-.05), (.3, Y+.08)], .9)
    return mb, col
@er_slate
def mountain_fabric_shop(_):
    """Bottega delle stoffe: tetto curvo col timpano sul fronte, tendaggi viola e blu, banchi coperti di sete, rotoli e teli appesi ai lati."""
    mb = MB(); S, R = el_rng('mountain_fabric_shop'); H = EF_H
    X, Y = 2.2, 2.05; px, y0, y1, top = 1.62, -1.22, 1.45, 2.68
    col = ef_base(mb, S, X, Y)
    col += ef_posts(mb, R, S, px, y0, y1, top)
    with put(mb, 0, .1, 0, 90): er_gable(mb, R, 1.78, 2.08, top+.04, top+1.28, 8, 4)
    for y, sg in ((y0-.04, -1), (y1+.04, 1)):                                                        # timpani
        es_add(mb, [(-px, y, top+.1), (px, y, top+.1), (0, y, top+1.05)], [(0, 1, 2) if sg < 0 else (2, 1, 0)], '#86603E', .9)
        for x in (-px-.12, px+.12): es_beam2(mb, R, (x, y+sg*.03, top+.08), (0, y+sg*.03, top+1.14), .11, .09, ES_RED)
        es_wood(mb, R, (0, y+sg*.04, top+.55), (.13, .08, .96), ES_RED, 2)
        for x in (-.7, .7): es_wood(mb, R, (x, y+sg*.04, top+.36), (.09, .06, .56), ES_RED, 2)
    es_wood(mb, R, (0, y0-.08, top+.16), (2*px+.3, .08, .12), ES_RED, 0)
    # banchi: fronte (due), fianchi
    col.append(ef_counter(mb, R, -.62, -1.30, 1.86, .74, .80))
    col.append(ef_counter(mb, R, 1.02, -1.30, 1.18, .74, .66))
    col.append(ef_counter(mb, R, -1.55, .12, .56, 1.98, .80))
    col.append(ef_counter(mb, R, 1.55, .12, .56, 1.98, .80))
    # sete distese che ricadono dal banco di sinistra
    for i, c in enumerate((0, 1, 2, 3, 4, 5, 7, 8)):
        ef_silk(mb, -1.36+i*.205, -1.69, H+.815+.003*(i % 3), .205, .66+.07*((i*3) % 4)/3, .66, EF_SILK[c])
    # rotolo aperto col fiore
    es_tube(mb, [(.56, -1.12, H+.76), (1.50, -1.12, H+.76)], .11, '#E6DCC0', L3(10, 8, 6), smooth=True)
    es_tube(mb, [(.50, -1.12, H+.76), (1.56, -1.12, H+.76)], .035, '#8A603C', L3(6, 5, 4))
    def sheet_(u, v):
        x = lerp(.60, 1.46, u)+.12*max(0, v-.5)
        if v < .5: return Vector((x, lerp(-1.12, -1.71, v*2), H+.675+.19*max(0, 1-v*7)))
        q = (v-.5)*2; return Vector((x, -1.71-.05*q-.03*math.sin(u*8)*q, H+.675-.60*q))
    eg_cloth(mb, sheet_, [0, .1, .3, .5, .7, .9, 1], [], [lambda u: '#C9A24A' if u < .1 or u > .9 else '#EDE4CC'], 10, weight=lambda u, v: max(0, v-.5)*.5)
    for i in range(L3(9, 5, 0)):
        u, v = R.uniform(.18, .82), R.uniform(.1, .95); p = sheet_(u, v)+Vector((0, -.014, .016)); r = R.uniform(.022, .04)
        es_add(mb, [p+Vector((-r, 0, 0)), p+Vector((0, -r*.5, -r*.5)), p+Vector((r, 0, 0)), p+Vector((0, r*.5, r))], [(0, 1, 2, 3)], R.choice(('#C85A7A', '#6AA442', '#E07A24')), 1.1)
    # pile di stoffe piegate
    def pile(x, y, z, w, d, k, o=0):
        for i in range(k):
            es_block(mb, R, (x+R.uniform(-.02, .02), y, z+.04+i*.082), (w, d, .075), EF_SILK[(i*2+o) % 9], R.uniform(-4, 4), jit=.03, bev=.02 if C.lod == 0 else 0, r=PLASTER, k=1.)
    pile(1.55, -.45, H+.80, .46, .56, 4, 1); pile(1.55, .25, H+.80, .46, .56, 3, 4)
    pile(-1.55, .05, H+.80, .46, .60, 3, 2); pile(-.45, -1.05, H+.80, .52, .36, 2, 5)
    em_bolts(mb, R, -1.55, .72, H+.80, ('#3F8E70', '#B4371F', '#3D5178', '#C9A24A', '#7A3A72'), .46, .085)
    # lampada d'ottone, tazza e vaso col loto
    es_rev_at(mb, -1.25, -1.08, H+.80, ((.12, 0, .7), (.04, .05, 1.1), (.11, .15, 1.2), (.10, .19, .9), (.03, .27, 1.1), (0, .34, 1.2)), L3(10, 8, 6), ES_BRASS)
    es_rev_at(mb, 1.52, -.98, H+.80, ((.07, 0, .7), (.12, .12, 1.0), (.05, .28, 1.15), (.08, .33, 1.)), L3(10, 8, 6), '#5A6880', True)
    for a in range(5):
        q = a*1.26; es_tube(mb, [(1.52, -.98, H+1.08), (1.52+.13*math.cos(q), -.98+.13*math.sin(q), H+1.33+.05*(a % 2))], [.012, .008], '#4E7F38', 3, caps=False)
    for k, (r, zz, c) in enumerate(((.13, H+1.46, '#F4EEE0'), (.07, H+1.50, '#F6D8DC'))):
        for i in range(6):
            q = i*math.pi/3+k*.5; d = Vector((math.cos(q), math.sin(q), 0)); t = Vector((-d.y, d.x, 0)); p = Vector((1.52, -.98, zz-.06))
            es_add(mb, [p, p+d*r*.6+t*r*.4+Vector((0, 0, .04)), p+d*r+Vector((0, 0, .10)), p+d*r*.6-t*r*.4+Vector((0, 0, .04))], [(0, 1, 2, 3)], c, 1.15)
    el_leaflet(mb, R, (1.34, -1.02, H+1.28), .15, '#5F8A3C', 3.4, .08)
    # scaffali sul fondo con le stoffe
    ef_shelves(mb, R, -1.45, 1.45, 1.30, (H+.62, H+1.12, H+1.62))
    col.append(((-1.5, 1.12, H), (1.5, 1.52, H+2.0)))
    for j, z in enumerate((H+.65, H+1.15, H+1.65)):
        for i, x in enumerate((-1.15, -.70, -.28, .28, .72, 1.15)):
            for k in range(2):
                em_wood(mb, R, (x, 1.24, z+.045+k*.09+((i+j) % 2)*.02*k), (.38, .28, .08), EF_SILK[(i+2*j+k*3) % 9], 0)
    # tendaggi: drappeggi ad arco sul fronte e tende raccolte ai pali
    def swag(x0, x1, y, z, drop, c, edge):
        f = lambda u, v: Vector((lerp(x0, x1, u), y-.07*math.sin(math.pi*u)*math.sin(v*9)*.5, z-v*(.12+drop*math.sin(math.pi*u))))
        eg_cloth(mb, f, [i/7 for i in range(8)], [lambda u: .84], [c, edge], L3(8, 8, 6), top=z, weight=lambda u, v: .03+v*.05)
    swag(-px, -.02, y0-.13, top-.05, .46, EF_INDIGO, '#C9A24A'); swag(.02, px, y0-.15, top-.05, .42, EF_PURPLE, '#C9A24A')
    def curtain(sx, c):
        def f(u, v):
            w = lerp(.62, .10, min(1, v*1.7)) if v < .6 else lerp(.10, .34, (v-.6)/.4)
            return Vector((sx*(px-.08-u*w), y0-.11-.05*math.sin(u*14)*(w*2), lerp(top-.08, H+.86, v)))
        eg_cloth(mb, f, [i/6 for i in range(7)], [], [c], 12, top=top, weight=lambda u, v: v*.12)
        es_ring(mb, (sx*(px-.13), y0-.11, lerp(top-.08, H+.86, .6)), .075, .022, '#C9A24A', 'z', L3(10, 8, 6))
    curtain(-1, EF_PURPLE); curtain(1, EF_PURPLE)
    for sx in (-1, 1):
        with put(mb, sx*(px+.04), 0, 0, 90): swag(y0+.1, .12, 0, top-.14, .34, EF_INDIGO if sx < 0 else EF_PURPLE, '#C9A24A')
    # teli appesi ai bastoni che sporgono dai fianchi
    for sx, cols_ in ((-1, ('#2E8E9A', '#3F8E70', '#8A2E4A', '#7A3A72')), (1, ('#E07A24', '#E8A03A', '#34407A', '#C85A7A'))):
        ef_pole(mb, (sx*(px-.1), y0-.02, top-.12), (sx*(px+1.0), y0-.02, top-.12), .035, '#8A603C', False)
        for i, c in enumerate(cols_):
            x = sx*(px+.24+i*.22); L = 1.25+.28*((i*5+(sx > 0)) % 3)/2
            es_cloth(mb, R, [(x, y0-.02-.012*(i % 2), top-.10), (x+sx*.02, y0-.07, top-.10-L*.5), (x+sx*.05, y0-.05, top-.10-L)], .25, c, across=(1, 0, 0), sway=.035)
    er_lamp(mb, R, .28, y0-.34, top-.02, 1.25); em_wood(mb, R, (.28, y0-.2, top), (.07, .36, .07), EM_DARK, 1)
    # verdure, vasi di fiori, gradino
    ef_basket(mb, 1.86, -1.55, H, .27, .19, EF_WICKER[0]); ef_greens(mb, R, 1.86, -1.55, H+.16, 8, .46, 20)
    for x, y, s in ((-1.9, -1.68, .42), (1.95, -.55, .40), (.35, -1.90, .30)):
        es_rev_at(mb, x, y, H, ((.11, 0, .7), (.17, .22, 1.1), (.14, .23, .7), (0, .20, .6)), L3(10, 8, 6), '#A0603A')
        er_bush(mb, R, (x, y, H+.17), s*.85, 7)
        for _ in range(L3(6, 3, 0)):
            p = Vector((x+R.uniform(-.14, .14), y+R.uniform(-.15, .05), H+.17+s*R.uniform(.55, .8)))
            es_add(mb, [p+Vector((-.035, 0, 0)), p+Vector((0, -.035, .015)), p+Vector((.035, 0, 0)), p+Vector((0, .035, .015))], [(0, 1, 2, 3)], '#E8A0B8', 1.15)
    el_block(mb, S, (1.05, -1.90, .10), (1.0, .34, .2), 0, S.choice(EL_FLAG), .05)
    el_moss(mb, R, [(x, -Y, R.uniform(.05, .13)) for x in (-1.6, -.5, .5, 1.8)], (.07, .12))
    es_grass(mb, R, [(-X-.05, -1.3), (-X-.06, .8), (X+.05, -.2), (X+.06, 1.2), (-1.3, -Y-.08), (.4, -Y-.07), (1.7, -Y-.06), (-.4, Y+.08)], .9)
    return mb, col
@er_slate
def mountain_basket_shop(_):
    """Bottega del cestaio: tettoia di bambu' e ardesia, banco da lavoro, ceste appese, cappelli di paglia, fasci di canne e scala."""
    mb = MB(); S, R = el_rng('mountain_basket_shop'); H = EF_H
    X, Y = 2.4, 1.9; px, y0, y1, top = 1.85, -1.20, 1.35, 2.55
    col = ef_base(mb, S, X, Y, soil=True)
    for x in (-px, px):
        for y in (y0, y1):
            es_slate(mb, R, (x, y, H+.04), (.30, .30, .12), R.uniform(-15, 15), jit=.1, bev=.02)
            ef_pole(mb, (x, y, H), (x, y, top+.08), .085, '#A8542E' if y < 0 else EF_BAMBOO[3])
            col.append(((x-.1, y-.1, H), (x+.1, y+.1, top)))
        ef_pole(mb, (x, y0-.3, top-.06), (x, y1+.3, top-.06), .062, EF_BAMBOO[1])
    for y in (y0, y1):
        ef_pole(mb, (-px-.4, y, top+.06), (px+.45, y, top+.06), .07, EF_BAMBOO[0])
        for x in (-px, px): ef_pole(mb, (x, y, top-.55), (x-math.copysign(.48, x), y, top+.02), .042, EF_BAMBOO[2], False)
    # tetto a due falde dritte, ardesia povera su canne
    for sg in (-1, 1):
        f = lambda u, v, sg=sg: Vector((lerp(-2.25, 2.25, u)*(1 if sg < 0 else -1), sg*lerp(1.85, .0, v)+.08, top+.03+.98*v))
        er_tiles(mb, R, f, 9, 4)
        for u in (0, .25, .5, .75, 1): ef_pole(mb, f(u, -.05)+Vector((0, 0, -.14)), f(u, 1)+Vector((0, 0, -.14)), .042, EF_BAMBOO[2], False)
        ef_pole(mb, f(-.03, .02)+Vector((0, 0, -.07)), f(1.03, .02)+Vector((0, 0, -.07)), .055, EF_BAMBOO[1])
    ef_pole(mb, (-2.45, .08, top+1.09), (2.45, .08, top+1.09), .08, EF_BAMBOO[0])
    for x in (-px, px):
        ef_pole(mb, (x, .08, top), (x, .08, top+.92), .06, EF_BAMBOO[3], False)
        for sg in (-1, 1): ef_pole(mb, (x, .08+sg*1.45, top+.1), (x, .08, top+.78), .045, EF_BAMBOO[2], False)
    # graticcio sul fondo
    for i in range(15):
        x = -px+.2+i*(2*px-.4)/14; es_bar(mb, (x, y1+.02, H), (x+R.uniform(-.02, .02), y1+.02, H+1.75+R.uniform(-.08, .08)), .048, .048, R.choice(EF_BAMBOO))
    for z in (H+.45, H+1.45): ef_pole(mb, (-px, y1-.02, z), (px, y1-.02, z), .04, EF_BAMBOO[3], False)
    col.append(((-px, y1-.08, H), (px, y1+.08, H+1.75)))
    # banco da lavoro
    col.append(ef_counter(mb, R, -.02, -1.02, 3.0, .86, .72))
    zt = H+.72
    ef_cone(mb, -1.05, -.98, zt, .52, .34, '#B8904E')
    for x, y, z, r in ((-.22, -1.18, zt, .27), (.28, -.88, zt, .25), (.42, -1.22, zt+.005, .23), (-.30, -.80, zt+.01, .2)): ef_disc(mb, x, y, z, r)
    ef_basket(mb, 1.12, -.92, zt, .20, .34, EF_WICKER[0])
    for i in range(6):                                                                             # lame e punteruoli
        x = .62+i*.13; es_bar(mb, (x, -1.36, zt+.015), (x+.1, -1.14, zt+.015), .04, .018, '#4E5A74'); es_bar(mb, (x-.05, -1.47, zt+.018), (x, -1.36, zt+.018), .05, .035, '#8A603C')
    # ceste appese alla trave davanti e sul fianco
    for x, y, z, r, h, k in ((-1.38, -1.14, top-.62, .24, .30, 0), (-.80, -1.08, top-.55, .22, .30, 1), (2.22, -.70, top-.66, .25, .32, 2), (2.20, .02, top-.56, .24, .30, 0), (-.15, 1.18, top-.68, .2, .28, 1)):
        ef_pole(mb, (min(x, px), y, top-.02), (x, y, top-.02), .03, EF_BAMBOO[2], False) if x > px else None
        ef_basket(mb, x, y, z, r, h, EF_WICKER[k], handle=True)
        es_rope(mb, [(x, y, z+h+r*.85), (x, y, top+.02)], .012)
    ef_cone(mb, .55, 1.12, H+1.25, .40, .24, '#A8844A', rx=62)
    ef_cone(mb, 2.02, -1.40, H+1.62, .38, .22, rx=68, ry=12)
    for i, x in enumerate((.02, .05)):                                                              # matasse di fibra
        es_ring(mb, (x, 1.24-.03*i, H+1.55), .19-.035*i, .022, ('#B8924A', '#8A6838')[i], 'y', L3(9, 8, 7))
    # fascio di canne appoggiato a sinistra
    for i in range(16):
        x = -2.28+(i % 6)*.095+R.uniform(-.02, .02); y = -1.35+(i//6)*.12+R.uniform(-.03, .03)
        ef_pole(mb, (x, y-.12, H), (x+.34+R.uniform(-.04, .04), y+.12, H+2.15+R.uniform(-.2, .25)), .043, R.choice(EF_BAMBOO), i % 2 == 0)
    er_tiny(es_lash, mb, (-1.91, -1.23, H+1.0), 'z', .30, .19, 3, .03); er_tiny(es_lash, mb, (-1.87, -1.21, H+1.09), 'z', .30, .19, 1, .03)
    col.append(((-2.35, -1.55, H), (-1.72, -.9, H+2.0)))
    # scala
    with put(mb, -2.45, -.55, H, -8, 0, 8):
        for y in (-.22, .22): ef_pole(mb, (0, y, 0), (.02, y*.8, 2.35), .045, EF_BAMBOO[1])
        for i in range(6): z = .28+i*.36; ef_pole(mb, (0, -.24+.008*i, z), (0, .24-.008*i, z), .028, EF_BAMBOO[3], False)
    col.append(((-2.55, -.82, H), (-2.25, -.28, H+1.8)))
    # catasta di canne davanti a destra e altre appoggiate
    for j, k in enumerate((7, 6, 4)):
        for i in range(k):
            y = -1.76+(i+j*.5)*.092; z = H+.05+j*.078
            ef_pole(mb, (1.02+R.uniform(-.06, .06), y-.05, z), (2.28+R.uniform(-.08, .08), y+.10, z), .045, R.choice(EF_BAMBOO), (i+j) % 3 == 0)
    er_tiny(es_lash, mb, (1.65, -1.47, H+.13), 'x', .34, .17, 2, .03)
    col.append(((.95, -1.85, H), (2.35, -1.1, H+.27)))
    for i in range(10):
        x = 1.0+i*.095; ef_pole(mb, (x, .55+R.uniform(-.1, .1), H), (x+.42, 1.22, H+1.2+R.uniform(-.15, .2)), .035, R.choice(EF_BAMBOO), False)
    col.append(((1.0, .45, H), (2.3, 1.3, H+1.0)))
    # ceste, cappello e sgabello a terra
    ef_basket(mb, -1.28, -1.68, H, .33, .36, EF_WICKER[1]); ef_disc(mb, -1.28, -1.68, H+.29, .26, '#A8824A')
    ef_cone(mb, .42, -1.68, H, .46, .48, '#B8904E')
    er_stool(mb, R, -.45, -1.70, H)
    ef_basket(mb, 1.72, .15, H, .26, .34, EF_WICKER[2])
    col += [((-1.62, -2.0, H), (-.94, -1.36, H+.4)), ((.02, -2.05, H), (.82, -1.3, H+.42))]
    em_beam(mb, R, (px, y0, top-.3), (px-.02, y0-.34, top-.28), .06, .06, EM_DARK); er_lamp(mb, R, px-.02, y0-.34, top-.29, 1.3)
    # trucioli, cespuglio ed erba
    for i in range(L3(60, 26, 0)):
        x, y = R.uniform(-2.3, 2.3), R.uniform(-1.85, -1.3); a = R.uniform(0, 3.14); d = Vector((math.cos(a), math.sin(a), 0))*R.uniform(.05, .13); w = Vector((-d.y, d.x, 0))*.18; p = Vector((x, y, H+.02+.015*R.random()))
        es_add(mb, [p-d, p-w, p+d, p+w], [(0, 1, 2, 3)], R.choice(('#E0C080', '#D2AC66', '#ECD49A')), 1.)
    er_bush(mb, R, (2.34, -.95, H), .6, 20)
    es_grass(mb, R, [(-X-.02, -1.75), (-X-.04, .7), (-2.0, -1.82), (X+.02, -.35), (X+.02, 1.3), (.95, -Y-.04), (-.3, Y+.05), (1.3, Y+.05)], 1.3)
    return mb, col
EIGHT_SHOPFRONTS = {f.__name__: f for f in (mountain_food_stall, mountain_fabric_shop, mountain_basket_shop)}
