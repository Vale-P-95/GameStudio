# Quarta revisione delle stanze, gruppo E (eseguito da hollow_plains_interiors.py): quattro case di Stillmere.
# Le quattro stanze passano da grow() (1,3 in pianta, 1,15 in altezza): at_final() accetta le misure finali e torna a quelle della pianta.
def at_final(rm, x, y, k=1.3, band=.75):
    """Dalla posizione che si vuole nella stanza finita a quella da dare a rm.put."""
    f = lambda u, H: math.copysign(H-(k*H-abs(u)), u) if k*H-abs(u) < band else u*(H-band)/(k*H-band)
    return f(x, rm.info['size'][0]/2), f(y, rm.info['size'][1]/2)
def cord_line(mb, pts, r=.008, col=ROPE, k=1): tube(mb, pts, r, col=col, n=6, reg=PLASTER, k=k)
# ---------- casa della nonna
def knit_sock(mb, x, y, z, s, a, b, rz=0):
    """Calzetta a righe appesa per l'orlo: gamba, tallone, punta."""
    with put(mb, x, y, z, rz, s=s):
        for i in range(6): turn(mb, [(.041-.001*i, -.030*(i+1), .92), (.045-.001*i, -.030*i-.015, 1), (.041-.001*i, -.030*i, .92)], (a, b)[i % 2], (0, 0, 0), PLASTER, 14)
        turn(mb, [(.047, -.004, .85), (.052, .010, 1), (.048, .028, 1), (.030, .026, .55)], b, (0, 0, 0), PLASTER, 16)
        soft(mb, (.006, 0, -.232), (.092, .080, .075), b, 2.2, .02, 12, 8); [soft(mb, (.048+.026*i, 0, -.236-.004*i), (.050, .078-.004*i, .064-.003*i), (a, b)[i % 2], 2.4, .02, 12, 8) for i in range(3)]; soft(mb, (.120, 0, -.244), (.062, .066, .054), b, 2, .02, 12, 8)
def p_sock_line(R, L=1.75, drop=.20):
    """Le calze dei nipoti legate sotto la trave, dalla piu' grande alla piu' piccola; l'ultima e' ancora spaiata. L'origine e' nel centro della trave."""
    mb = MB(); g = lambda t: Vector((L*(t-.5), 0, -drop-.10*math.sin(math.pi*t))); cord_line(mb, [g(i/20) for i in range(21)], .008)
    for s_ in (-1, 1): lash(mb, (s_*L/2, 0, 0), .128, (1, 0, 0), 3, .010); cord_line(mb, [(s_*L/2, -.02, -.12), (s_*L/2, 0, -drop)], .008)
    P = (('#A8432F', '#EADFC6', 1.30, 2), ('#3E6E86', '#D9B45A', 1.14, 2), ('#5E8A5A', '#EADFC6', .98, 2), ('#8E5A86', '#E6C8B4', .84, 2), ('#D98A3A', '#4F9486', .70, 1)); t = .07
    for a, b, s, n in P:
        for j in range(n): p = g(t); knit_sock(mb, p.x, p.y, p.z-.030*s, s, a, b, 8*(-1)**j); box(mb, R, (p.x, 0, p.z+.004), (.016, .030, .060), '#C99A5E', 2, bev=.003); t += .064+.050*s
        t += .020
    return mb
def pressed_flower(mb, R, x, y, z, kind, h, col):
    """Fiore di palude pressato sulla carta."""
    c = '#5E7A46'; tip = Vector((x+.012*(kind-1), y, z+h)); tube(mb, [(x, y, z), (x+.012, y, z+h*.5), tip], .0035, .0025, c, 5, PLASTER, 4)
    for i in range(4): q = z+h*(.14+.15*i); s_ = (-1)**i; [soft(mb, (x+s_*(.020+.014*j), y, q+.012*j), (.034, .006, .016), ('#6E8A4E', '#5E7A46')[j], 2, .1, 8, 4) for j in range(2)]
    if kind == 0: [soft(mb, (tip.x+.022*math.cos(a), y-.002, tip.z+.022*math.sin(a)-.012), (.028, .006, .024), col, 2, .05, 8, 4) for a in (1.2566*i for i in range(5))]; soft(mb, (tip.x, y-.005, tip.z-.009), (.018, .008, .018), '#D9A23A', 2, 0, 8, 4)
    elif kind == 1: [soft(mb, (tip.x+.010*(-1)**i, y-.002, tip.z-.052+.014*i), (.024-.0015*i, .007, .020), tuple_hex(col, .92+.04*(i % 3)), 2, .1, 8, 4) for i in range(6)]
    else: [(tube(mb, [tip-Vector((0, 0, .035)), (tip.x+.034*u, y, tip.z+.006-.010*abs(u))], .002, col=c, n=4, reg=PLASTER, k=1), soft(mb, (tip.x+.034*u, y-.003, tip.z+.002-.010*abs(u)), (.022, .008, .016), col, 2, .2, 8, 4)) for u in (-1.2, -.6, 0, .6, 1.2)]
def p_summer_frames(R):
    """Un fiore pressato per ogni estate passata coi nipoti; l'ultima cornice aspetta la prossima."""
    mb = MB(); K = ((-.46, .16, .27, .36, '#8A5A36', '#E8C24A', 0), (-.13, .21, .25, .30, '#4F9486', '#8E6EC0', 1), (.20, .15, .28, .38, '#A8564A', '#F2ECDC', 2), (.52, .20, .24, .28, '#8A5A36', '#D8694A', 0), (-.34, -.20, .30, .24, '#D9B45A', '#F2ECDC', 2), (.02, -.22, .26, .32, '#8A5A36', '#C9587A', 1), (.37, -.20, .30, .26, '#5E8296', None, 0))
    for x, z, w, h, c, f, k in K:
        with put(mb, x, 0, z, 0, 0, R.uniform(-1.8, 1.8)):
            box(mb, R, (0, -.014, 0), (w-.02, .012, h-.02), '#F0E4C8', 0, bev=.001); [box(mb, R, (0, -.024, s_*(h/2-.012)), (w, .036, .026), c, 0, bev=.007) for s_ in (-1, 1)]; [box(mb, R, (s_*(w/2-.012), -.024, 0), (.026, .036, h), c, 2, bev=.007) for s_ in (-1, 1)]; cord_line(mb, [(-w*.28, -.012, h/2), (0, -.008, h/2+.055), (w*.28, -.012, h/2)], .004); soft(mb, (0, -.014, h/2+.045), (.018, .026, .018), BRASS, 2, 0, 8, 5)
            if f: pressed_flower(mb, R, -.004, -.024, -h*.36, k, h*.62, f)
    return mb
def p_knit_table(R, w=.86, d=.44, h=.66):
    """Tavolino da lavoro della nonna: maglioncino a righe ancora sui ferri, bottoni in ordine di colore, puntaspilli, gomitolo che scappa."""
    mb = MB(); c = '#9A6C44'; box(mb, R, (0, -d/2, h-.018), (w, d, .036), c, 0, bev=.012); box(mb, R, (0, -d/2, h-.085), (w-.10, d-.08, .10), tuple_hex(c, .9), 0, bev=.008)
    for i in (-1, 1): box(mb, R, (i*w*.21, -d+.030, h-.085), (w*.36, .020, .078), '#4F9486', 0, bev=.006); soft(mb, (i*w*.21, -d+.012, h-.098), (.028, .028, .028), BRASS, 2, 0, 10, 7)
    for sx in (-1, 1):
        for y in (-.055, -d+.055): turn(mb, [(.018, 0, .7), (.024, .05, .9), (.016, .10, .9), (.026, h*.45, 1), (.017, h*.72, .95), (.026, h*.78, 1), (.026, h-.05, 1)], c, (sx*(w/2-.065), y, 0), W_PAINT[1], 12, 1)
    box(mb, R, (0, -d/2, .16), (w-.14, d-.12, .024), c, 0, bev=.008)
    A, B = hx('#D98A3A'), hx('#EADFC6'); T = hx('#4F9486'); st = lambda u, v: T if v < .10 else (A if int(v*9) % 2 else B); f = lambda u, v: Vector((-.17+.27*(u-.5)*(1+.05*math.sin(v*5)), -d+.09+.26*v, h+.006+.026*math.sin(math.pi*u)**.5+.003*math.sin(u*70)))
    dyed_sheet(mb, f, 26, 18, lambda u, v: tuple(q*(.90 if int(u*26) % 2 else 1.02) for q in st(u, v)))
    for s_ in (-1, 1): [soft(mb, (-.17+s_*(.155+.024*i), -d+.315-.022*i, h+.004), (.064, .078, .036), ('#D98A3A', '#EADFC6')[i % 2], 2.4, .02, 12, 7) for i in range(4 if s_ < 0 else 2)]
    [rod(mb, (-.17-s_*.20, -d+.345+.012*s_, h+.030), (-.17+s_*.15, -d+.350+.010*s_, h+.046), .005, '#C9B08A', .003, 7) for s_ in (-1, 1)]; [soft(mb, (-.17-s_*.205, -d+.345+.012*s_, h+.022), (.018, .018, .018), '#A8432F', 2, 0, 8, 6) for s_ in (-1, 1)]
    for x, y, c_, hh in ((.14, -.10, '#A8432F', .12), (.24, -.085, '#D9B45A', .10), (.335, -.11, '#3E6E86', .13)):
        turn(mb, [(.036, 0, .8), (.038, .010, 1), (.038, hh*.78, 1), (.030, hh*.90, 1), (.030, hh, 1), (0, hh, 1)], tuple_hex(c_, 1.1), (x, y, h), PLASTER, 16); turn(mb, [(.034, hh, .8), (.034, hh+.020, 1), (0, hh+.022, 1)], '#C99A5E', (x, y, h), n=14); [soft(mb, (x+.038*math.cos(a), y+.038*math.sin(a), h+.015+q), (.020, .020, .020), tuple_hex(c_, 1.4), 2, 0, 8, 5) for a, q in ((-2.2, .01), (-1.5, .03), (-.9, .012), (-1.9, .05), (-1.2, .052))]
    soft(mb, (.10, -.25, h), (.088, .088, .060), '#B8452E', 2.2, .03, 16, 9); [rod(mb, (.10+.020*math.cos(q), -.25+.020*math.sin(q), h+.050), (.10+.034*math.cos(q), -.25+.034*math.sin(q), h+.092), .0018, STEEL, n=4) for q in range(5)]; [turn(mb, [(.012, 0, .9), (.013, .003, 1), (0, .004, 1)], c_, (x, y, h), PLASTER, 10) for x, y, c_ in ((.24, -.24, '#EADFC6'), (.28, -.27, '#EADFC6'), (.255, -.30, '#4F9486'), (.32, -.235, '#EADFC6'))]
    yarnball(mb, R, .10, -d*.52, .172, .070, '#D98A3A'); yarnball(mb, R, -.08, -d*.45, .172, .062, '#EADFC6'); yarnball(mb, R, -.24, -d*.55, .172, .066, '#4F9486'); yarnball(mb, R, -.30, -d-.16, 0, .058, '#D98A3A'); cord_line(mb, [(-.27, -d+.10, h+.02), (-.30, -d-.02, h-.01), (-.33, -d-.07, h*.5), (-.27, -d-.10, .04), (-.20, -d-.20, .006), (-.28, -d-.24, .008), (-.30, -d-.17, .05)], .0045, '#D98A3A', 5); return mb
def p_cradle_mobile(R, drop=1.25):
    """Giostrina di feltro sopra la culla: luna, stelle, nuvole e una barca, appese a un cerchio di salice."""
    mb = MB(); cord_line(mb, [(0, 0, .12), (0, 0, -drop+.24)], .007); r = .24; ring_rod(mb, (0, 0, -drop), r, .011, '#C99A5E', 28, reg=W_PAINT[1]); [cord_line(mb, [(0, 0, -drop+.24), (r*math.cos(a), r*math.sin(a), -drop)], .004) for a in (0, 2.094, 4.189)]; soft(mb, (0, 0, -drop+.21), (.05, .05, .05), '#A8564A', 2, 0, 12, 8)
    star5 = [(.075*(1 if i % 2 == 0 else .46)*math.sin(.6283*i+math.pi), -.075*(1 if i % 2 == 0 else .46)*math.cos(.6283*i+math.pi)) for i in range(10)]; star5 = star5[::-1] if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(star5, star5[1:]+star5[:1])) < 0 else star5
    moon = [(.090*math.cos(a), .090*math.sin(a)) for a in (lerp(.9, 5.38, i/14) for i in range(15))]+[(.034+.068*math.cos(a), .068*math.sin(a)) for a in (lerp(5.15, 1.13, i/12) for i in range(13))]
    boat = [(-.10, .0), (-.065, -.05), (.065, -.05), (.10, .0)]; sail = [(-.012, .008), (.075, .008), (-.012, .115)]; H = ((0, .34, 'moon'), (1, .20, 'star'), (2, .40, 'cloud'), (3, .24, 'boat'), (4, .36, 'star'), (5, .20, 'cloud'))
    for i, q, k in H:
        a = 1.0472*i; x, y = r*math.cos(a), r*math.sin(a); z = -drop-q; cord_line(mb, [(x, y, -drop), (x, y, z+.06)], .003, '#EADFC6')
        with put(mb, x, y, z, 30*i+12):
            if k == 'moon': cut_shape(mb, moon, -.012, .024, '#E8CF86')
            elif k == 'star': cut_shape(mb, star5, -.011, .022, ('#D98A3A', '#4F9486')[i % 4 == 0])
            elif k == 'cloud': [soft(mb, (u, 0, w_), (s, .034, s*.8), '#F2ECDC', 2, .03, 12, 8) for u, w_, s in ((-.05, -.035, .075), (.0, -.035, .105), (.052, -.035, .075))]
            else: cut_shape(mb, boat, -.014, .028, '#A8432F'); cut_shape(mb, sail, -.008, .016, '#EADFC6'); rod(mb, (-.016, 0, -.01), (-.016, 0, .125), .004, '#8A5A36', n=6)
    mb.hung = True; return mb
@enrich('marsh_gran_house')
def _(rm, R, F):                                                                                        # la nonna fa le calze a tutti: arriva un nipotino, e la culla e' gia' pronta
    relight(rm, 1.05); at = lambda x, y: at_final(rm, x, y)
    rm.put(p_cradle(R, '#5E9A94', '#B07C46'), *at(2.72, 2.12), -28); rm.put(p_cradle_mobile(R), *at(2.68, 2.14), 10, 3.36/1.15, 'Ceiling', False); rm.put(p_rug_round(R, .74, ('#D9C49A', '#4F9486', '#EADFC6', '#D98A3A')), *at(2.66, 2.10), 0, .004, solid=False)
    x, _y = at(2.30, 3.0); on_wall(rm, F, 'WallBack', p_summer_frames(R), x+2.8, 1.56, out=.05, solid=False); rm.light('omni', (*at(2.0, 1.75), 1.7), '#FFB968', .45, 3.2)
    x, _y = at(2.60, -3.0); on_wall(rm, F, 'WallFront', p_knit_table(R), 2.8-x, out=.06); rm.light('omni', (*at(2.4, -2.3), 1.35), '#FFB968', 1.0, 2.8)
    rm.put(p_sock_line(R), *at(1.45, -1.17), 0, 2.73/1.15, 'Ceiling', False); rm.put(p_rug_round(R, .46, ('#5E8296', '#EADFC6', '#A8564A')), *at(-1.62, .92), 0, .004, solid=False)
# ---------- casa delle erbe
def physic_plant(mb, R, x, y, z, kind, h):
    """Pianta medicinale viva: 0 calendula, 1 salvia viola, 2 achillea bianca, 3 consolida a foglia larga."""
    G = (('#6E9A40', '#82AC4C', '#557F34'), ('#7E9A6E', '#94AC80', '#6A8A60'), ('#5F8A4C', '#7BA058', '#4C7434'), ('#4E7E3E', '#6A9A4A', '#5A8A44'))[kind]
    if kind == 3:
        for i in range(13): a, e, L = 2.4*i, R.uniform(.5, 1.25), h*R.uniform(.7, 1.05); d = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); p = Vector((x, y, z))+d*L*.25; leaf_to(mb, R, p, p+d*L*.8+Vector((0, 0, -.05*L)), G)
        return
    for i in range(7):
        a = 2.4*i; q = .035*math.sqrt(i); b = Vector((x+q*math.cos(a), y+q*math.sin(a), z)); t = b+Vector((R.uniform(-.05, .05)+q*.9*math.cos(a), R.uniform(-.04, .04)+q*.9*math.sin(a), h*R.uniform(.72, 1.))); tube(mb, [b, b.lerp(t, .5)+Vector((.008, 0, 0)), t], .0035, .0025, G[2], 4, PLASTER, 2)
        [leaf(mb, R, b.lerp(t, R.uniform(.05, .75)), R.uniform(.055, .095), G) for _ in range(5)]
        if kind == 0: [soft(mb, (t.x+.018*math.cos(u), t.y+.018*math.sin(u), t.z), (.026, .026, .012), ('#F0962E', '#F2B23A')[i % 2], 2, .05, 7, 4) for u in (1.0472*j for j in range(6))]; soft(mb, (t.x, t.y, t.z+.002), (.022, .022, .016), '#8A4A1E', 2, 0, 7, 4)
        elif kind == 1: [soft(mb, (t.x+.006*(-1)**j, t.y, t.z-.075+.019*j), (.026-.002*j, .024-.002*j, .022), ('#7A5AA8', '#9474C4')[j % 2], 2, .1, 7, 4) for j in range(6)]
        else: [(tube(mb, [t-Vector((0, 0, .03)), t+Vector((.030*math.cos(u), .030*math.sin(u), .006))], .002, col=G[2], n=4, reg=PLASTER, k=1), soft(mb, (t.x+.030*math.cos(u), t.y+.030*math.sin(u), t.z+.002), (.030, .030, .014), '#F6F0E2', 2, .2, 7, 4)) for u in (1.2566*j for j in range(5))]; soft(mb, (t.x, t.y, t.z+.004), (.030, .030, .014), '#F2E6C4', 2, .2, 7, 4)
def p_physic_boat(R, L=1.62, b=.29, D=.27, H=.50):
    """L'orto dei semplici in un vecchio barchino sui cavalletti: calendula, salvia, achillea e consolida, ognuna col suo stecco."""
    mb = MB(); B = lambda t: b*max(.0, 1-abs(2*t-1)**2.6)**.62+.012; Z = lambda t: .11*abs(2*t-1)**3; hull = lambda t, a: Vector((L*(t-.5), B(t)*math.sin(a), H+Z(t)+D*(1-math.cos(a)**.8 if math.cos(a) > 0 else 1)))
    C3 = [hx(c) for c in ('#7E9A78', '#7E9A78', '#E6D8B4', '#6E8E6A', '#C9973E')]
    def cs(u, v): q = abs(2*v-1)*5; k = min(4, int(q)); s = .78 if (q % 1) < .10 else 1.; return tuple(c*s*(1+.22*n3((u*9, v*5, 3), 1.4)) for c in C3[k])
    dyed_sheet(mb, lambda u, v: hull(u, lerp(-math.pi/2, math.pi/2, v)), 34, 30, cs, .010)
    for s_ in (-1, 1): tube(mb, [hull(i/20, s_*math.pi/2)+Vector((0, 0, .006)) for i in range(21)], .017, col='#8E6A42', n=7, reg=W_PAINT[1], k=1)
    for s_ in (-1, 1): p = hull(.5+s_*.5, 0); seg(mb, R, (p.x, 0, H+.06), (p.x+s_*.035, 0, H+D+.18), (.045, .055), '#8E6A42', .010)
    e = hx('#5A4030'); sheet(mb, lambda u, v: Vector((L*.95*(u-.5), (B(.025+.95*u)-.018)*(2*v-1), H+D-.045+.022*n3((u*11, v*4, 1), 1.5))), 30, 8, PLASTER, lambda u, v: tuple(c*(1+.5*n3((u*40, v*12, 2), 1.)) for c in e), lambda u, v: (.2+.4*u, .2+.3*v))
    for x in (-.46, .46):                                                                                # cavalletti a X
        for s_ in (-1, 1): seg(mb, R, (x, s_*.27, .02), (x, -s_*.215, H+.09), (.055, .045), '#7E6242', .010)
        seg(mb, R, (x, -.18, .13), (x, .18, .13), (.045, .040), '#7E6242', .008)
    seg(mb, R, (-.46, 0, .13), (.46, 0, .13), (.045, .040), '#7E6242', .008); z = H+D-.03
    for x, y, k, h in ((-.60, 0, 2, .26), (-.44, .09, 2, .34), (-.42, -.10, 2, .28), (-.22, .07, 3, .27), (-.18, -.10, 3, .24), (-.02, .10, 1, .36), (.05, -.08, 1, .32), (.18, .07, 1, .34), (.34, -.09, 0, .22), (.36, .09, 0, .27), (.50, 0, 0, .24), (.63, .01, 3, .18)): physic_plant(mb, R, x, y, z, k, h)
    for x, c in ((-.50, '#F2ECDC'), (-.10, '#5E8A5A'), (.12, '#7A5AA8'), (.44, '#E8962E')): rod(mb, (x, -.17, z-.03), (x, -.215, z+.13), .006, '#C99A5E', n=6, reg=W_PAINT[1]); box(mb, R, (x, -.218, z+.135), (.060, .010, .045), '#EADFC6', 0, bev=.003); soft(mb, (x, -.226, z+.122), (.026, .008, .026), c, 2, 0, 8, 5)
    return mb
def p_drip_rack(R, w=.90, h=1.06):
    """Il colatoio delle tinture: sacchetti di lino che gocciolano nei vasi, ognuno del colore della sua erba, un lumino dietro per guardare in trasparenza."""
    mb = MB(); c = '#8E6A42'; d = .30
    for sx in (-1, 1): box(mb, R, (sx*(w/2-.03), -d/2, h/2), (.055, .055, h), c, 2, bev=.010); box(mb, R, (sx*(w/2-.03), -d/2, .025), (.060, .36, .05), c, 1, bev=.010); soft(mb, (sx*(w/2-.03), -d/2, h-.01), (.075, .075, .075), '#6E8E6A', 2.2, 0, 14, 9)
    box(mb, R, (0, -d/2, h-.10), (w-.05, .050, .060), c, 0, bev=.010); [box(mb, R, (0, -d/2, z), (w-.05, d, .032), tuple_hex(c, 1.08), 0, bev=.008) for z in (.46, .16)]
    for i, (x, q) in enumerate(((-.27, '#C27A2A'), (0, '#74863A'), (.27, '#84445E'))):
        y = -d/2-.075; box(mb, R, (x, -d/2-.045, h-.10), (.026, .080, .026), c, 1, bev=.005); ring_rod(mb, (x, y-.030, h-.10), .078, .008, IRONC, 24); y -= .030
        turn(mb, [(.004, h-.36, .75), (.030, h-.31, .85), (.060, h-.21, .95), (.080, h-.115, 1), (.088, h-.094, 1), (.078, h-.092, .9), (.060, h-.150, .7), (0, h-.165, .7)], '#EFE6D2', (x, y, 0), PLASTER, 20); turn(mb, [(.006, h-.362, 1), (.032, h-.310, 1), (.052, h-.240, 1)], tuple_hex(q, 1.15), (x, y, 0), PLASTER, 20); soft(mb, (x, y, h-.168), (.118, .118, .045), ('#8A6A2E', '#5E7238', '#6E4A5A')[i], 2, .18, 14, 7); soft(mb, (x, y, h-.41), (.014, .014, .024), q, 2, 0, 8, 6); soft(mb, (x, y, h-.47), (.011, .011, .018), q, 2, 0, 8, 6)
        o = getattr(mb, 'cls', None); mb.cls = (0., .12); lv = (.13, .10, .15)[i]; turn(mb, [(.060, .476, .8), (.066, .486, 1), (.066, .476+lv, 1.05), (0, .478+lv, 1.1)], q, (x, y+.055, 0), PLASTER, 20); turn(mb, [(.066, .477+lv, .95), (.066, .640, 1), (.052, .662, 1), (.056, .672, 1), (.048, .660, .8), (.060, .636, .8), (.060, .479+lv, .8)], '#C9DCD2', (x, y+.055, 0), PLASTER, 20); mb.cls = o
    [candle(mb, R, x, -.055, .476, .10) for x in (-.135, .135)]
    for i in range(7): x = -.33+.11*i; H_ = (.13, .16, .12, .17, .14, .12, .16)[i]; bottle(mb, x, -d/2-.03*(i % 2), .176, ('#4E7A4E', '#8A5A2E', '#3E6E7E', '#7A3E5A', '#8E8A3A')[i % 5], H_, .034)
    return mb
def p_fever_curtain(R, L=1.95, up=.62, H=1.98):
    """Tenda leggera attorno al letto dei malati, raccolta ai due capi con un cordone: pertica appesa alle travi, foglie stampate. L'origine e' alla pertica."""
    mb = MB(); pole(mb, R, (-L/2-.08, 0, 0), (L/2+.08, 0, 0), .024, '#8E6A42', .08); A, B, C_ = hx('#A9C48E'), hx('#5E8452'), hx('#DCE8C6')
    for s_ in (-1, 1): cord_line(mb, [(s_*L*.42, 0, 0), (s_*L*.42, 0, up)], .010); lash(mb, (s_*L*.42, 0, 0), .034, (1, 0, 0), 4, .008)
    def cloth(x0, x1, tie, n):
        s_ = -1 if x0 < 0 else 1; xw = s_*L/2
        def f(u, v): t = 1-v; g = .62*math.exp(-((t-tie)/.20)**2)+.18*t; x = lerp(x0, x1, u); x = lerp(x, xw-s_*.10, g); a = .040*(1-.35*math.exp(-((t-tie)/.12)**2)); return Vector((x, a*math.sin(u*6.2832*n)+.008*math.sin(v*9+u*4), -.030-H*t))
        def cs(u, v): m = math.hypot(((u*n*1.5) % 1-.5)*1.0, ((v*13+.5*(int(u*n*1.5) % 2)) % 1-.5)*1.3); q = B if v < .045 or m < .27 else hue_mix(A, C_, v); return tuple(c*(.90+.10*math.sin(u*6.2832*n)) for c in q)
        dyed_sheet(mb, f, 10*n, 44, cs); k = round(n*1.5); [ring_rod(mb, (lerp(x0, x1, (i+.5)/k), 0, -.004), .034, .005, BRASS, 14, 'x') for i in range(k)]; p = [f(i/12, 1-tie) for i in range(13)]; xa, xb = min(q.x for q in p), max(q.x for q in p); xm, rw = (xa+xb)/2, (xb-xa)/2+.012
        for dz in (-.012, .012): cord_line(mb, [(xm+rw*math.cos(a), .052*math.sin(a), -.03-H*tie+dz) for a in (6.2832*i/20 for i in range(21))], .012, '#C9973E')
        for q in (-.02, .03): tube(mb, [(xm+q, -.055, -.03-H*tie), (xm+q*1.4, -.075, -.12-H*tie), (xm+q*1.5, -.065, -.23-H*tie)], .009, .013, '#C9973E', 6, PLASTER, 3)
    cloth(-L/2+.02, -L/2+.62, .56, 6); cloth(L/2-.42, L/2-.02, .56, 4); return mb
def hue_mix(a, b, t): return tuple(lerp(p, q, t) for p, q in zip(a, b))
@enrich('marsh_herb_house')
def _(rm, R, F):                                                                                        # la febbre di palude si cura qui: le erbe crescono nel barchino, colano nel lino, finiscono al capezzale
    relight(rm, .90); at = lambda x, y: at_final(rm, x, y)
    rm.put(p_physic_boat(R), *at(1.30, -.98), 24); x, _y = at(2.50, -3.0); on_wall(rm, F, 'WallFront', p_drip_rack(R), 2.8-x, out=.05); rm.light('omni', (*at(2.45, -2.6), .62), '#FFB45E', 1.0, 2.6, True)
    rm.put(p_fever_curtain(R), *at(-2.36, 1.30), 90, 2.36/1.15, 'Ceiling', False); rm.put(p_rug_oval(R, .72, .40, ('#7E9A6E', '#EFE6D2')), *at(-1.92, 1.30), 90, .004, solid=False)
# ---------- la casa piu' antica
def hand_mark(mb, x, z, s, col, tilt=0, left=False, y=0.):
    """Impronta di mano in ocra sull'argilla: palmo, quattro dita, pollice."""
    k = -1 if left else 1; w_ = '#000000'
    with put(mb, x, y, z, 0, 0, tilt):
        soft(mb, (0, 0, -.045*s), (.082*s, .005, .088*s), col, 2.5, .06, 14, 6)
        for i, (u, L, a) in enumerate(((-.030, .066, -9), (-.010, .078, -2), (.011, .072, 4), (.030, .056, 12))):
            with put(mb, k*u*s, 0, .036*s, 0, 0, k*a): soft(mb, (0, 0, 0), (.0185*s, .0045, L*s), tuple_hex(col, .96), 2.6, .06, 8, 5)
        with put(mb, k*.040*s, 0, -.022*s, 0, 0, k*48): soft(mb, (0, 0, 0), (.021*s, .0045, .062*s), tuple_hex(col, .96), 2.6, .06, 8, 5)
def p_hand_wall(R):
    """Le mani di tutti quelli che hanno abitato la casa: ocra, gesso, ruggine e fumo; in basso, la piu' fresca e' di un bambino."""
    mb = MB(); O, W, K, B = '#D9922E', '#EADDBE', '#8E2F22', '#3E2A22'
    H = ((-.56, .18, 1.25, K, -8, 0), (-.40, .28, 1.3, W, 5, 1), (-.23, .16, 1.2, O, -4, 0), (-.05, .26, 1.32, K, 9, 1), (.12, .13, 1.2, W, -10, 0), (.42, .06, 1.25, B, 6, 1), (.58, .16, 1.15, O, 12, 0), (-.50, -.07, 1.05, O, 8, 1), (-.32, -.02, 1.2, B, -6, 0), (-.14, -.08, 1.1, K, 2, 1), (.04, -.09, .95, O, -8, 0), (.24, -.05, 1.22, K, 4, 0), (.55, -.10, 1.1, W, -5, 1), (-.42, -.26, .72, W, -10, 0), (-.26, -.27, .62, K, 7, 1), (-.02, -.28, .80, W, 3, 0), (.36, -.24, .74, O, -7, 1))
    [hand_mark(mb, *q[:3], q[3], q[4], bool(q[5]), -.004) for q in H]; hand_mark(mb, .17, -.29, .52, '#4E9A92', 6, False, -.006)
    for i in range(18): x = -.66+.078*i; soft(mb, (x, -.004, .425+.010*math.sin(i*1.3)), (.026, .005, .030), (O, K, W)[i % 3], 2, .15, 8, 4)      # una ditata per ogni inverno
    return mb
def p_lineage_band(R, cols=5, D=.86, a=.066):
    """La fascia della casa, tessuta da ogni generazione: scende e risale sui pioli perche' e' troppo lunga, e in fondo pende ancora la navetta."""
    mb = MB(); w = a*2*cols; box(mb, R, (0, -.022, .02), (w+.10, .044, .095), '#5E4232', 0, bev=.014); [spiral(mb, s_*(w/2-.02), .02, .026, '#C9A06A', -.048, .004, 1.8, s_) for s_ in (-1, 1)]; P = [Vector((-w/2+a, 0, .012))]
    for i in range(cols):
        x = -w/2+a+2*a*i; dn = i % 2 == 0; E = D-.10*((i//2) % 2)-.03*i if i < cols-1 else D*.70; P += [Vector((x, 0, lerp(0, -E, q/8) if dn else lerp(-(D-.10*(((i-1)//2) % 2)-.03*(i-1)), 0, q/8))) for q in range(9)]
        if i < cols-1: zc = P[-1].z; P += [Vector((x+a-a*math.cos(t), 0, zc-(1 if dn else -1)*a*math.sin(t))) for t in (math.pi*q/8 for q in range(1, 8))]
    P = [p for i, p in enumerate(P) if i == 0 or (p-P[i-1]).length > 1e-4]; S = [0.]; [S.append(S[-1]+(q-p).length) for p, q in zip(P, P[1:])]; n = len(P); hw = .052
    for i in range(1, cols-1, 2): x = -w/2+2*a+2*a*i; rod(mb, (x, 0, .0), (x, -.105, .008), .016, '#8A6240', n=10, reg=W_PAINT[1])
    rod(mb, (-w/2+a, 0, .012), (-w/2+a, -.105, .02), .016, '#8A6240', n=10, reg=W_PAINT[1]); T = [(P[min(n-1, i+1)]-P[max(0, i-1)]).normalized() for i in range(n)]
    PAL = (('#8E3A26', '#D9B87A'), ('#3E3A4A', '#C9A06A'), ('#A8662E', '#EADDBE'), ('#5E6E3A', '#D9B87A'), ('#7A2E3A', '#E0A04A'), ('#2F5E6A', '#EADDBE'), ('#B8502E', '#F0E0B8'), ('#4E9A92', '#F0E0B8'))
    M = 5; m = S[-1]
    def at_s(s):
        j = next((i for i in range(1, n) if S[i] >= s), n-1); q = (s-S[j-1])/max(1e-6, S[j]-S[j-1]); return P[j-1].lerp(P[j], q), T[j-1].lerp(T[j], q).normalized()
    def c_(u, v):
        s = u*m; k = min(7, int(s/m*8)); q = (s/m*8) % 1; c, e = PAL[k]; x = abs(2*v-1)
        if x > .82 or q < .03: return hx(e)
        z = (q*9) % 1; g = (abs(z-.5)*2+x*1.1 < .72) if k % 3 == 0 else (abs(((q*14) % 1)-.5)*2 < abs(x-.25)*1.6 and x < .7) if k % 3 == 1 else (int(q*18)+int(x*3)) % 3 == 0
        return hx(e) if g else hx(c)
    def f(u, v): p, t = at_s(u*m); return p+Vector((t.z, 0, -t.x))*(2*v-1)*hw+Vector((0, -.052-.010*math.sin(u*37), 0))
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_; dyed_sheet(mb, f, 300, 10, c_, .003); mb.cls = o; e = P[-1]
    [tube(mb, [(e.x-hw+.012+.0135*i, -.055, e.z), (e.x-hw+.010+.0140*i, -.060, e.z-.05), (e.x-hw*.8+.0115*i, -.058, e.z-.11)], .0032, .002, ('#4E9A92', '#F0E0B8')[i % 2], 4, PLASTER, 2) for i in range(9)]; seg(mb, R, (e.x+.03, -.066, e.z-.06), (e.x+.045, -.066, e.z-.24), (.030, .012), '#D9B27A', .005); return mb
def p_gourd_ring(R, r=.86, drop=2.25, top=1.05):
    """Cerchio di salice sopra il fuoco con otto zucche traforate accese, mazzi e canne: ogni famiglia ne porto' una alla casa. Appeso al colmo con tre corde."""
    mb = MB(); z = -drop; P = [(r*(1+.018*math.sin(3*a))*math.cos(a), r*(1+.018*math.sin(3*a))*math.sin(a), z+.012*math.sin(2*a)) for a in (6.2832*i/32 for i in range(33))]; tube(mb, P, .034, col='#6E4C36', n=9, reg=W_PAINT[1], k=1); tube(mb, [(p[0]*.985, p[1]*.985, p[2]+.034) for p in P], .020, col='#8A6240', n=8, reg=W_PAINT[1], k=1)
    rope(mb, (0, 0, .14), (0, 0, z+top), ROPE, .015, 10); lash(mb, (0, 0, z+top), .034, (0, 0, 1), 6, .013)
    for i in range(3): a = 2.0944*i+.3; p = Vector((r*math.cos(a), r*math.sin(a), z)); rope(mb, p, (0, 0, z+top), ROPE, .011, 9); lash(mb, p, .058, (-math.sin(a), math.cos(a), 0), 5, .011)
    for i in range(8):
        a = 6.2832*(i+.5)/8; x, y = r*math.cos(a), r*math.sin(a); s = (1.05, .86, .96, .78)[i % 4]; d = (.13, .20, .10, .24)[i % 4]; zb = z-d-.30*s; c = ('#C4702E', '#B8862E', '#A8522A', '#8E7A34')[i % 4]
        cord_line(mb, [(x, y, z), (x+.006, y, z-d*.5), (x, y, z-d)], .007); lash(mb, (x, y, z), .040, (-math.sin(a), math.cos(a), 0), 3, .008)
        turn(mb, [(0, zb, .6), (.055*s, zb+.006*s, .8), (.105*s, zb+.055*s, .98), (.110*s, zb+.10*s, 1.02), (.078*s, zb+.165*s, 1), (.044*s, zb+.205*s, 1), (.050*s, zb+.240*s, 1), (.034*s, zb+.275*s, .95), (.012*s, zb+.300*s, .8), (0, zb+.302*s, .7)], c, (x, y, 0), PLASTER, 20, 1); rod(mb, (x, y, z-d-.012), (x, y, z-d+.030), .011*s, '#5E4A2A', n=7)
        for k in range(10):
            t = .6283*k
            for zz, rr, q in ((.10, .108, .030), (.145, .092, .019), (.055, .102, .019)):
                if q < .02 or k % 2 == i % 2:
                    u = t+(.314 if q < .02 else 0)
                    with glow(mb, '#FFC65E'): soft(mb, (x+rr*s*math.cos(u), y+rr*s*math.sin(u), zb+zz*s-q*s/2), (q*s*.62, q*s*.62, q*s*1.1), '#FFC65E', 2, 0, 7, 4)
                    mb.t = None
    for i in range(8):                                                                                   # tra una zucca e l'altra: canne e perle di legno
        a = 6.2832*i/8; x, y = r*math.cos(a), r*math.sin(a)
        if i % 2: [rod(mb, (x+R.uniform(-.02, .02), y+R.uniform(-.02, .02), z-.02), (x+R.uniform(-.06, .06), y+R.uniform(-.06, .06), z-R.uniform(.22, .34)), .007, R.choice(('#C9A961', '#A98A4A', '#D9BE7E')), .004, 6) for _ in range(9)]; lash(mb, (x, y, z-.05), .034, (0, 0, 1), 3, .008, '#8E3A26')
        else: cord_line(mb, [(x, y, z), (x, y, z-.26)], .005); [soft(mb, (x, y, z-.09-.055*k), (.044, .044, .040), ('#8E3A26', '#EADDBE', '#2F5E6A')[k], 2, 0, 12, 8) for k in range(3)]; [soft(mb, (x+.012*q, y, z-.33), (.026, .012, .10), ('#EADDBE', '#5E4232')[q % 2], 2.4, .05, 8, 7) for q in (-1, 0, 1)]
    mb.hung = True; return mb
@enrich('marsh_oldest_house')
def _(rm, R, F):                                                                                        # la prima casa della palude: le mani di chi ci ha vissuto, la fascia di famiglia, le zucche accese sul fuoco
    relight(rm, 1.18); at = lambda x, y: at_final(rm, x, y); z = 4.84/1.15; rm.put(p_gourd_ring(R), .03, 0, 0, z, 'Ceiling', False)
    [rm.light('omni', (.03+.62*math.cos(a), .62*math.sin(a), z-2.42), '#FFB45E', 1.25, 4.6, True) for a in (.6, 2.7, 4.8)]
    x, _y = at(2.42, 3.0); on_wall(rm, F, 'WallBack', p_hand_wall(R), x+2.8, 1.46, out=.055, solid=False); _x, y = at(3.5, -.53); on_wall(rm, F, 'WallRight', p_lineage_band(R), 2.4-y, 1.82, out=.05, solid=False); rm.light('omni', (*at(2.9, -.5), 1.6), '#FFB45E', .9, 2.8)
    rm.put(p_fur_hide(R, .66, ('#C2A07A', '#A47E5C', '#DCC4A0', '#8E6E50')), *at(-2.55, 1.16), 6, .002, solid=False)
# ---------- stanza di guardia
def bearing_patch(mb, P, z, col, w=.10, s=2.2):
    """Pezza di vernice a terra, consumata a chiazze: P antioraria vista dall'alto."""
    c = hx(col); k = len(P); mb.add([(x, y, z) for x, y in P], [tuple(range(k))], [uv(PLASTER, .5+.2*x, .5+.2*y) for x, y in P], [tuple(q*(1-w+2.2*w*n3((x*s, y*s, 4), 1.6)) for q in c) for x, y in P], smooth=False)
def bearing_stroke(mb, P, z, w, col):
    """Pennellata a terra lungo una linea."""
    for a, b in zip(P, P[1:]):
        dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy) or 1; ex, ey = dx/L*w*.4, dy/L*w*.4; nx, ny = -dy/L*w/2, dx/L*w/2; bearing_patch(mb, [(a[0]-nx-ex, a[1]-ny-ey), (b[0]-nx+ex, b[1]-ny+ey), (b[0]+nx+ex, b[1]+ny+ey), (a[0]+nx-ex, a[1]+ny-ey)], z, col)
def p_bearing_floor(R, r=1.42, hole=.50):
    """La rosa dei rilevamenti dipinta sulle assi attorno al lanternone: otto punte e otto segni per i luoghi della palude che si vedono dalle finestre."""
    mb = MB(); T, C, O, K = '#3E7E7C', '#EFE2C2', '#C9552F', '#D9A23A'; z = .010; N = 96
    for r0, r1, col in ((r-.055, r, T), (r-.095, r-.075, K), (r*.655-.012, r*.655+.012, T)): [bearing_patch(mb, [(ra*math.cos(a), ra*math.sin(a)) for ra, a in ((r0, 6.2832*i/N), (r1, 6.2832*i/N), (r1, 6.2832*(i+1)/N), (r0, 6.2832*(i+1)/N))], z, col) for i in range(N)]
    for k, (q, w, cs, zz) in enumerate(((.66, .60, (T, '#5C9A94'), z+.002), (.92, .60, (O, C), z+.005))):
        for i in range(4):
            a = 1.5708*i+(.7854 if k == 0 else 0)
            for s_ in (-1, 1):
                b = a+s_*.42; p0, p1, p2 = (hole*.72*math.cos(a), hole*.72*math.sin(a)), (hole*w*1.55*math.cos(b), hole*w*1.55*math.sin(b)), (r*q*math.cos(a), r*q*math.sin(a)); n = 7
                for j in range(n):
                    g = lambda t: (lerp(p1[0], p2[0], t), lerp(p1[1], p2[1], t)); h_ = lambda t: (lerp(p0[0], p2[0], t), lerp(p0[1], p2[1], t)); Q = [h_(j/n), g(j/n), g((j+1)/n), h_((j+1)/n)]; Q = Q[::-1] if s_ > 0 else Q; bearing_patch(mb, Q, zz, cs[(s_+1)//2])
    [bearing_stroke(mb, [(ra*math.cos(6.2832*i/48), ra*math.sin(6.2832*i/48)) for ra in (r-.095, r-(.17 if i % 6 == 0 else .135))], z+.003, .012, T) for i in range(48)]
    disc = lambda x, y, q, n=14: [(x+q*math.cos(6.2832*k/n), y+q*math.sin(6.2832*k/n)) for k in range(n)]; up = lambda a, b, n=9: [(math.cos(lerp(a, b, k/n)), math.sin(lerp(a, b, k/n))) for k in range(n+1)]
    wave = lambda y0: [[(-.13+.026*k, y0+.022*math.sin(k*1.257)-.011), (-.13+.026*(k+1), y0+.022*math.sin((k+1)*1.257)-.011), (-.13+.026*(k+1), y0+.022*math.sin((k+1)*1.257)+.011), (-.13+.026*k, y0+.022*math.sin(k*1.257)+.011)] for k in range(10)]
    G = (wave(.045)+wave(0)+wave(-.045),                                                                 # acqua alta
         [[(-.085, -.10), (.085, -.10), (.085, .01), (-.085, .01)], [(-.125, .02), (.125, .02), (0, .125)]],   # villaggio
         [[(-.018, -.12), (.018, -.12), (.018, -.06), (-.018, -.06)], [(-.10, -.06), (.10, -.06), (0, .04)], [(-.08, .0), (.08, .0), (0, .085)], [(-.055, .055), (.055, .055), (0, .135)]],     # bosco
         [[(.10*c, .10*q) for c, q in up(k*.35+.9, k*.35+1.25, 1)]+[(.045+.068*c, .068*q) for c, q in up(k*.35+1.25, k*.35+.9, 1)] for k in range(13)],        # luna
         [[(-.13, -.02), (-.075, -.09), (.075, -.09), (.13, -.02)], [(-.008, .0), (.085, .0), (-.008, .13)], [(-.075, .0), (-.022, .0), (-.022, .10)]],      # barca
         [[(x-.010, -.11), (x+.010, -.11), (x+l+.008, h), (x+l-.008, h)] for x, l, h in ((-.06, -.03, .05), (0, .0, .08), (.055, .03, .04))]+[[(x-.020, h), (x+.020, h), (x+.020, h+.055), (x, h+.075), (x-.020, h+.055)] for x, h in ((-.09, .045), (0, .075), (.085, .035))],                                           # canneto
         [disc(0, 0, .055)]+[[(.075*math.cos(a-.16), .075*math.sin(a-.16)), (.075*math.cos(a+.16), .075*math.sin(a+.16)), (.125*math.cos(a), .125*math.sin(a))][::1] for a in (.7854*k for k in range(8))],               # sole che sorge
         [[(-.14, -.07), (.03, -.07), (-.055, .085)], [(-.02, -.07), (.14, -.07), (.065, .045)]])                # colline
    for i, g in enumerate(G):
        a = .7854*i+.3927; q = r*.835; ca, sa = math.cos(a-1.5708), math.sin(a-1.5708)
        for L in g: bearing_patch(mb, [(q*math.cos(a)+u*ca-v*sa, q*math.sin(a)+u*sa+v*ca) for u, v in L], z+.004+.0005*(i % 3), (O, T)[i % 2])
    return mb
def p_pennant_ring(R, r=2.93, n=6):
    """Bandierine di segnale tese da un palo all'altro sotto la corona del tetto: gia' a misura finale."""
    mb = MB(); C_ = r/math.cos(math.pi/8)-.12; V = [Vector((C_*math.cos(.7854*(i+.5)), C_*math.sin(.7854*(i+.5)), 0)) for i in range(8)]; cs = ('#C9452E', '#EFE2C2', '#3E7E7C', '#E2A83A', '#34507A', '#EFE2C2', '#D9703A')
    for i in range(8):
        a, b = V[i], V[(i+1) % 8]; e = (b-a).normalized(); N_ = Vector((-(a+b).x, -(a+b).y, 0)).normalized(); L = (b-a).length; g = lambda t: a.lerp(b, t)-Vector((0, 0, .10*math.sin(math.pi*t))); cord_line(mb, [g(j/14) for j in range(15)], .008); lash(mb, a, .030, (0, 0, 1), 3, .008)
        for j in range(n):
            t = (j+.5)/n; w = L/n*.74; H = .22; k = (i*n+j); sw = k % 3 == 1; c1, c2 = hx(cs[k % 7]), hx(cs[(k*3+2) % 7]); h_ = lambda u, v, t=t, w=w: g(t+(u-.5)*w/L)+e*0-Vector((0, 0, H*(1-v)))+N_*(.016*math.sin(u*5+k)*(1-v)+.02*(1-v)*math.sin(k*1.7)); tri_ = (lambda u, v, h_=h_: h_(.5+(u-.5)*max(.03, v), v)) if not sw else (lambda u, v, h_=h_: h_(u, min(1, v+.28*(1-v)*abs(1-2*abs(u-.5))*1.)))
            dyed_sheet(mb, tri_, 6, 6, lambda u, v, k=k, c1=c1, c2=c2: c2 if (k % 4 == 0 and .34 < v < .67) or (k % 4 == 2 and u > .5) else c1, .003)
    return mb
def signal_lamp(mb, R, x, y, z, col, core, s=1.):
    """Lampada da segnale: vetro colorato, cappello e gabbia d'ottone; pende dal gancio in (x, y, z)."""
    with put(mb, x, y, z, 0, s=s):
        ring_rod(mb, (0, 0, -.035), .030, .0055, BRASS, 16, 'y'); turn(mb, [(.074, -.118, .8), (.082, -.112, 1), (.050, -.082, 1), (.022, -.070, 1), (.014, -.058, 1), (0, -.057, 1)], BRASS, (0, 0, 0), n=22)
        with glow(mb, col): lathe(mb, [(.052, -.262, .75), (.066, -.225, .95), (.068, -.170, 1), (.054, -.118, .85)], PLASTER, (0, 0, 0), n=22)
        mb.t = None; turn(mb, [(0, -.292, .7), (.066, -.292, .8), (.072, -.280, 1), (.058, -.262, 1), (.050, -.260, .9)], BRASS, (0, 0, 0), n=22)
        [tube(mb, [(.074*math.cos(a), .074*math.sin(a), -.116), (.080*math.cos(a), .080*math.sin(a), -.195), (.066*math.cos(a), .066*math.sin(a), -.284)], .0050, col=BRASS, n=6, reg=PLASTER, k=3) for a in (.4, 1.971, 3.542, 5.113)]; ring_rod(mb, (0, 0, -.195), .080, .0045, BRASS, 24)
def p_signal_staff(R, H=1.42):
    """L'asta dei segnali: quattro lampade di vetro colorato sui bracci e la tavola dei codici, dove i colori in fila dicono nebbia, piena, barca, ritorno."""
    mb = MB(); W = '#6E5A46'; box(mb, R, (0, -.03, -H/2), (.085, .055, H), W, 2, bev=.012); soft(mb, (0, -.045, -.015), (.075, .075, .075), BRASS, 2, 0, 14, 9)
    for i, (sx, z, c) in enumerate(((1, -.12, '#E2442E'), (-1, -.30, '#F2A83A'), (1, -.52, '#4EB27A'), (-1, -.72, '#4E8EC9'))): curve_seg(mb, R, (0, -.05, z-.13), (sx*.05, -.09, z-.015), (sx*.155, -.13, z), (.024, .026), W, 5); rod(mb, (0, -.05, z), (sx*.165, -.135, z), .011, BRASS, n=8); soft(mb, (sx*.168, -.136, z-.014), (.028, .028, .028), BRASS, 2, 0, 10, 7); signal_lamp(mb, R, sx*.150, -.128, z-.004, c, c, .92)
    zc = -H+.16; box(mb, R, (0, -.072, zc), (.34, .024, .30), '#33403E', 0, bev=.005); [box(mb, R, (0, -.078, zc+s_*.152), (.38, .036, .026), '#A87A4A', 0, bev=.006) for s_ in (-1, 1)]; [box(mb, R, (s_*.177, -.078, zc), (.026, .036, .30), '#A87A4A', 2, bev=.006) for s_ in (-1, 1)]; Q = ('#E2442E', '#F2A83A', '#4EB27A', '#4E8EC9')
    for j, row in enumerate(((0, 0), (0, 3), (1, 2), (2, 2, 2))):
        zz = zc+.105-.070*j; [soft(mb, (-.135+.046*k, -.088, zz-.015), (.030, .010, .030), Q[q], 2, 0, 12, 5) for k, q in enumerate(row)]
        P = (((.03, .010), (.05, .018), (.07, .008), (.09, .018), (.12, .010)), ((.03, -.012), (.05, .014), (.07, -.006), (.09, .020), (.12, .0)), ((.03, .004), (.05, -.014), (.10, -.014), (.12, .004), (.03, .004)), ((.03, -.012), (.03, .006), (.075, .024), (.12, .006), (.12, -.012)))[j]; cord_line(mb, [(x, -.086, zz+u) for x, u in P], .0035, '#EFE6D2')
    return mb
def p_vane_dial(R, r=.40, drop=.66):
    """Il quadrante del vento: l'asta della banderuola entra dal colmo e muove la freccia, si legge da sotto senza aprire le finestre."""
    mb = MB(); rod(mb, (0, 0, .05), (0, 0, -drop-.05), .015, IRONC, n=10); z = -drop; turn(mb, [(0, z, .95), (r, z, 1), (r+.012, z+.015, 1), (r, z+.030, .8), (0, z+.030, .7)], '#E6D8B4', (0, 0, 0), W_PAINT[1], 40); ring_rod(mb, (0, 0, z+.012), r+.008, .018, '#A9793C', 40); ring_rod(mb, (0, 0, z-.003), r*.72, .005, '#3E7E7C', 36)
    for i in range(3): a = 2.0944*i+.5; rod(mb, (r*math.cos(a), r*math.sin(a), z+.02), (.02*math.cos(a), .02*math.sin(a), z+.40), .007, IRONC, n=6)
    for i in range(16): a = .3927*i; q = .11 if i % 4 == 0 else .07 if i % 2 == 0 else .035; seg(mb, R, ((r-.03)*math.cos(a), (r-.03)*math.sin(a), z-.004), ((r-.03-q)*math.cos(a), (r-.03-q)*math.sin(a), z-.004), (.026 if i % 4 == 0 else .014, .008), '#C9452E' if i % 4 == 0 else '#3E7E7C', .002)
    with put(mb, 0, 0, z-.032, 38):
        seg(mb, R, (-.25, 0, 0), (.20, 0, 0), (.022, .014), '#C9452E', .003); mb.t = None
        for s_ in (1, -1): cut = [(.34, 0), (.19, .062), (.19, -.062)]; V = [(x, y, -.008*s_) for x, y in cut]; tint_poly(mb, V if s_ < 0 else V[::-1], '#C9452E'); V = [(-.20, 0, -.008*s_), (-.30, .075, -.008*s_), (-.36, .075, -.008*s_), (-.29, 0, -.008*s_), (-.36, -.075, -.008*s_), (-.30, -.075, -.008*s_)]; tint_poly(mb, V if s_ < 0 else V[::-1], '#C9452E')
    soft(mb, (0, 0, z-.075), (.060, .060, .060), BRASS, 2, 0, 14, 9); return mb
def tint_poly(mb, V, col):
    with tint(mb, col): mb.add(V, [tuple(range(len(V)))], [uv(PLASTER, .4+p[0], .4+p[1]) for p in V], [1.]*len(V), smooth=False)
@enrich('marsh_watch_room')
def _(rm, R, F):                                                                                        # chi veglia legge il vento sul soffitto, il luogo sul pavimento e risponde con le lampade
    relight(rm, 1.30); rm.put(p_bearing_floor(R), 0, .10, 0, 0, 'Base', False); rm.put(p_pennant_ring(R), .03, 0, 0, 2.52/1.15, 'Ceiling', False); rm.put(p_vane_dial(R), .03, .02, 0, 3.80/1.15, 'Ceiling', False)
    rm.put(p_signal_staff(R), *at_final(rm, -2.80, 1.30), 67.5, 2.00, 'WallLeft', False); rm.light('omni', (*at_final(rm, -2.35, 1.12), 1.95), '#FFB45E', .8, 3.4, True); rm.light('omni', (.6, -.2, 1.95), '#FFB45E', 1.4, 4.4)
FURNITURE.update({f.__name__[2:]: f for f in (p_sock_line, p_summer_frames, p_knit_table, p_cradle_mobile, p_physic_boat, p_drip_rack, p_fever_curtain, p_hand_wall, p_lineage_band, p_gourd_ring, p_bearing_floor, p_pennant_ring, p_signal_staff, p_vane_dial)})
