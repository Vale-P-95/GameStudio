"""Case su palafitte di Stillmere, terza parte (D-055, zero crediti), dai concept stillmere-interni-23, 24 e 25: casa piu' antica, casa del
pescatore, casa del ciabattino, stanza della vedetta, affumicatoio con la casa tonda sopra. Usa il guscio e i pezzi di hollow_plains_interiors_9.py."""
SOOT, BOG = '#4E3A2C', ('#4A3E36', '#54463C', '#423832', '#5C4C40', '#4E4038')
def moss(mb, R, x, y, w=.35, d=.18, k=26):
    """Muschio e fili d'erba che crescono fra le assi."""
    for _ in range(k): a, b, q = R.gauss(0, w*.36), R.gauss(0, d*.36), R.uniform(.025, .060); soft(mb, (x+a, y+b, .002), (q*2.1, q*1.7, q*.8), R.choice(('#56622C', '#626E32', '#4A5626', '#6E783A')), 2, .22, 8, 5)
    grass(mb, R, x, y, max(5, k//3), .09, ('#7E8E3C', '#94A24C', '#5F7030'))
def stump(mb, R, r=.21, h=.40, col='#6E4E36'):
    n = 30; J = [1+.10*math.sin(i*1.9)+R.uniform(-.05, .05) for i in range(n)]; f = lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a), h*v)))(6.2832*u, r*J[int(u*n) % n]*(1+.42*(1-v)**4*(.6+.4*math.sin(6.2832*u*5))))
    with tint(mb, col): sheet(mb, f, n, 6, W_PAINT[1], lambda u, v: (.72 if int(u*n) % 2 else 1.02)*lerp(.7, 1, v), lambda u, v: (tri_wave(u*3), .1+.5*v), flip=False)
    turn(mb, [(r*1.02, h-.006, .8), (r*.94, h+.004, 1), (0, h+.006, 1)], '#B08458', reg=ENDS[0], n=22)
def p_fur_stump(R, col='#A8876A'):
    mb = MB(); stump(mb, R); soft(mb, (0, 0, .375), (.50, .48, .11), tuple_hex(col, .8), 2.6, .05, 22, 9)
    for q, k, dz in ((.245, 64, -.13), (.225, 58, -.09), (.19, 52, -.05), (.145, 42, -.02), (.095, 28, 0), (.045, 14, .005)):                                      # ciocche a giri, dal bordo al centro
        for i in range(k):
            a = 6.2832*(i+R.uniform(-.3, .3))/k; c, d = math.cos(a), math.sin(a); l = R.uniform(.06, .11); z = .478+dz*.55 if q < .2 else .455+dz*.35; w = R.uniform(-.25, .25)
            tube(mb, [(q*c, q*d, z+.012), ((q+l*.55)*math.cos(a+w*.3), (q+l*.55)*math.sin(a+w*.3), z+.020-(.02 if q > .2 else 0)), ((q+l)*math.cos(a+w*.6), (q+l)*math.sin(a+w*.6), z-.012-(.085 if q > .2 else .012))], .0125, .002, tuple_hex(col, R.uniform(.80, 1.16)), 5, PLASTER, 2)
    return mb
def p_fire_ring(R, r=.60):
    """Focolare di pietre a terra, braci, ceppi incrociati, treppiede con catena e paiolo."""
    mb = MB()
    with tint(mb, '#4A3C34'): turn(mb, [(r*1.05, .0, .7), (r*.98, .035, .8), (r*.6, .045, .7), (0, .04, .6)], '#4A3C34', reg=PLASTER, n=26)
    for q, k, s in ((r*1.02, 17, .21), (r*.74, 13, .18), (r*1.22, 21, .13)):
        for i in range(k): a = 6.2832*(i+R.uniform(-.15, .15))/k; w = s*R.uniform(.85, 1.15); o = mb.M.copy(); mb.M = o @ Matrix.Translation((q*math.cos(a), q*math.sin(a), 0)) @ Matrix.Rotation(a+R.uniform(-.3, .3), 4, 'Z'); soft(mb, (0, 0, -.01), (w*.86, w*1.12, w*.62), R.choice(('#8A827A', '#756E68', '#9A9084', '#6A645E', '#A69A8A')), 2.6, .10, 14, 9, reg=S_PAINT[0]); mb.M = o
    with put(mb, 0, 0, .05): embers(mb, R, r*1.05, r*1.0, 44, .07, .85)
    for i in range(5): a = 6.2832*i/5+.3; pole(mb, R, (.36*math.cos(a), .36*math.sin(a), .10), (.04*math.cos(a+.6), .04*math.sin(a+.6), .24), .042, '#5A4030', .16, .034)
    with put(mb, 0, 0, .12): flame(mb, R, .46, .40, 6)
    T = Vector((0, 0, 1.42)); [pole(mb, R, (.80*math.cos(a), .80*math.sin(a), 0), (T.x-.10*math.cos(a), T.y-.10*math.sin(a), T.z+.14), .034, '#6E4C34', .14) for a in (.35, 2.45, 4.45)]; lash(mb, T, .085, k=6, t=.012); chain(mb, [(0, 0, 1.36), (0, 0, .90)], .040); o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, 0, .47))
    turn(mb, [(0, 0, .6), (.10, .008, .7), (.185, .07, .9), (.205, .14, 1), (.185, .20, .9), (.175, .215, 1), (.195, .235, 1), (.180, .238, .8), (.165, .20, .5), (0, .195, .5)], '#3E3A3A', reg=PLASTER, n=26, sm=1); turn(mb, [(.166, .203, .9), (0, .206, 1)], '#A8642E', reg=PLASTER, n=20)
    [soft(mb, (R.uniform(-.1, .1), R.uniform(-.1, .1), .200), (.05, .04, .02), R.choice(('#D98A3A', '#8E9A48', '#C9B07A')), 2, .1, 8, 5) for _ in range(9)]; tube(mb, [(.19*math.cos(q), 0, .22+.24*math.sin(q)) for q in (math.pi*i/12 for i in range(13))], .009, col=IRONC, n=7, reg=PLASTER, k=1); mb.M = o; return mb
def leafcut(mb, x, z, s=.10, a=0., y=0.):
    """Intaglio a foglia: fondo buio, orlo smussato chiaro e nervatura."""
    P = [(s*.34*math.sin(math.pi*t)*sg, s*(t-.5)) for t, sg in [(i/7, 1) for i in range(8)]+[(1-i/7, -1) for i in range(1, 7)]]; c, d = math.cos(a), math.sin(a); Q = [(x+u*c-v*d, z+u*d+v*c) for u, v in P]
    with tint(mb, '#241810'): mb.add([(u, y-.002, v) for u, v in Q], [tuple(range(len(Q)))], [uv(PLASTER, .5, .5)]*len(Q), [.5]*len(Q), smooth=False)
    tube(mb, [(u, y-.004, v) for u, v in Q+Q[:1]], .0055, col='#A8784E', n=5, reg=W_PAINT[1], k=1, caps=False)
def spiral(mb, x, z, r, col, y=-.055, t=.008, turns=2.2, sg=1):
    tube(mb, [(x+sg*r*(1-.92*i/30)*math.cos(6.2832*turns*i/30), y, z+r*(1-.92*i/30)*math.sin(6.2832*turns*i/30)) for i in range(31)], t, t*.6, col, 5, PLASTER, 1)
def p_box_bed(R, w=2.05, d=1.0, H=1.92):
    """Letto a armadio di quercia nera: tetto spesso, ante scorrevoli traforate a foglie, coperta a quadri e pelle. Lungo la parete, testata a destra."""
    mb = MB(); c = '#5E4030'; k = 9
    for i in range(k): box(mb, R, (-w/2+w*(i+.5)/k, -.03, H/2), (w/k-.006, .04, H), tuple_hex(c, R.uniform(.8, 1.0)), 2)
    for sx in (-1, 1): [box(mb, R, (sx*(w/2-.02), -d*(j+.5)/4, H/2), (.045, d/4-.006, H), tuple_hex(c, R.uniform(.9, 1.1)), 2) for j in range(4)]; box(mb, R, (sx*(w/2-.04), -d+.02, H/2), (.13, .13, H), '#6E4C36', 2, bev=.025)
    [box(mb, R, (0, -d*(j+.5)/4+.0, H+.05+.03*(3-j)), (w+.22, d/4+.05, .055), tuple_hex(c, R.uniform(.95, 1.15)), 0, bev=.014) for j in range(4)]; box(mb, R, (0, -d-.07, H-.02), (w+.24, .10, .16), '#7A543A', 0, bev=.025); [spiral(mb, x, H-.02, .045, '#A8784E', -d-.122, .006, 1.8, 1 if x < 0 else -1) for x in [-w*.42+w*.84*i/8 for i in range(9)]]
    box(mb, R, (0, -d+.03, .20), (w, .06, .38), '#6E4C36', 0, bev=.016); box(mb, R, (0, -d-.02, .40), (w+.02, .15, .05), '#7E583C', 0, bev=.014); [leafcut(mb, x, .20, .15, .9*(-1)**i, -d-.002) for i, x in enumerate([-w*.38+w*.76*i/7 for i in range(8)])]
    for x0, y in ((-w/2+.05, -d+.045), (w/2-.05-w*.25, -d+.045)):
        W = w*.25; [box(mb, R, (x0+W*(i+.5)/3, y, H/2+.18), (W/3-.004, .035, H-.42), tuple_hex('#6E4C36', R.uniform(.92, 1.1)), 2, bev=.006) for i in range(3)]; [box(mb, R, (x0+W/2, y-.022, z), (W, .025, .07), '#7E583C', 0, bev=.008) for z in (.50, H-.14)]
        [leafcut(mb, x0+W*(.27 if i % 2 else .72), .66+i*.125, .13, (.55 if i % 2 else -.55), y-.020) for i in range(8)]
    soft(mb, (0, -d/2+.02, .34), (w-.12, d-.16, .22), '#C9B48E', 5, .03, 26, 10)
    with put(mb, w/2-.20, -d/2+.01, 0, -90): quilt(mb, d-.24, w*.62, .575, ('#A85C3C', '#E2D2AE', '#4E8E80', '#D9C49A', '#8E4A34', '#E6D8B6', '#5E9A8A'), (8, 11), -.42, .10); fleece(mb, R, (0, -.52, .60), (d-.30, .34, .09), '#D9C6A4')
    with put(mb, w/2-.10, -d/2, 0, -90): [cushion(mb, (q, -.26, .64), .42, '#E2D6BC', -52, a, .16) for q, a in ((-d*.20, 6), (d*.20, -7))]
    with put(mb, -w/2+.55, -.10, 1.40): candle(mb, R, 0, 0, 0, .09); box(mb, R, (0, 0, -.02), (.22, .14, .03), c)
    return mb
def p_wild_man(R, w=1.95, h=.92):
    """Pannello di quercia intagliato e dipinto: l'uomo selvatico seduto fra le canne, col bastone (S04c)."""
    mb = MB(); W_ = '#7A5238'; Y = -.05
    [box(mb, R, (0, -.02, h*(i+.5)/5), (w, .04, h/5-.004), tuple_hex('#8E7250', R.uniform(.9, 1.06)), 0, bev=.004) for i in range(5)]
    P = lambda c, s, col, e=2.3, wb=.05: soft(mb, (c[0], Y+c[2] if len(c) > 2 else Y, c[1]-s[1]/2), (s[0], .07, s[1]), col, e, wb, 18, 12, W_PAINT[1])
    for i in range(16): x = -w*.47+w*.94*i/15; P((x, .10+.05*math.sin(i*2.1)), (.26, .22), ('#6E7A46', '#5E6A3C', '#7E8850')[i % 3])
    for i in range(12): x = -w*.45+.05*i if i < 6 else w*.16+.055*(i-6); z = .14; hh = R.uniform(.45, .68); tube(mb, [(x, Y-.005, z), (x+.02, Y-.01, z+hh*.6), (x+R.uniform(-.06, .06), Y-.01, z+hh)], .010, .005, '#8A9254', 5, PLASTER, 2); P((x+.0, z+hh), (.03, .10), '#6E4A2E', 2.2, 0); [leaf_to(mb, R, Vector((x, Y-.01, z+hh*q)), Vector((x+sg*.13, Y-.02, z+hh*q+.10)), ('#7E8A48', '#94A05A')) for q, sg in ((.35, 1), (.55, -1))]
    F_, S_ = '#7E4E30', '#B8845A'; P((0, .36), (.46, .52), F_, 2.6); [P((sg*.24, .44, -.012), (.20, .30), F_) for sg in (-1, 1)]                                    # torso e spalle
    [P((sg*.30, .18, -.018), (.44, .22), F_, 2.4) for sg in (-1, 1)]; [P((sg*.50, .12, -.02), (.17, .12), S_) for sg in (-1, 1)]                               # gambe incrociate e piedi
    P((.34, .30, -.020), (.13, .34), F_); P((.40, .20, -.026), (.11, .10), S_); P((-.36, .36, -.020), (.13, .30), F_); P((-.44, .46, -.028), (.11, .11), S_); tube(mb, [(-.58, Y-.05, .06), (-.48, Y-.055, .42), (-.38, Y-.05, .84)], .026, .034, '#A0744A', 9, W_PAINT[1], 3); P((-.37, .85, -.03), (.11, .13), '#8A6040', 2.2, .15)
    P((0, .70, -.018), (.21, .26), S_, 2.3, .02)
    for i in range(54):                                                                             # chioma, barba e pelo: ciocche intagliate una per una
        a = lerp(-.35, math.pi+.35, i/53); r0, r1 = .105, R.uniform(.17, .24); p = Vector((r0*math.cos(a), Y-.055, .72+r0*1.1*math.sin(a))); q = Vector((r1*math.cos(a)*1.05, Y-.040, .70+r1*.95*math.sin(a)-.05)); tube(mb, [p, (p+q)/2+Vector((.0, -.022, .02)), q], .013, .004, R.choice(('#6E3E22', '#8A5230', '#5E3620', '#9A6038')), 6, PLASTER, 2)
    for i in range(34): a = lerp(-1, 1, i/33); tube(mb, [(a*.095, Y-.062, .665-.02*(1-a*a)), (a*.12, Y-.080, .56), (a*.10+R.uniform(-.02, .02), Y-.070, .40+.10*abs(a)+R.uniform(-.03, .03))], .013, .004, R.choice(('#7A4628', '#8E5632', '#643A22', '#A0683E')), 6, PLASTER, 3)
    for _ in range(150):
        x, z = R.uniform(-.42, .42), R.uniform(.10, .58)
        if (x/.36)**2+((z-.36)/.27)**2 > 1 and not (abs(abs(x)-.30) < .19 and abs(z-.19) < .08): continue
        tube(mb, [(x, Y-.045, z), (x+.012, Y-.066, z-.03), (x+.004, Y-.050, z-.07)], .010, .003, R.choice(('#6E4228', '#8E5A38', '#7A4A2C', '#5E3822')), 5, PLASTER, 1)
    [soft(mb, (sg*.042, Y-.066, .705), (.026, .016, .015), '#2A1A12', 2, 0, 8, 6) for sg in (-1, 1)]; [tube(mb, [(sg*.075, Y-.062, .735), (sg*.045, Y-.074, .742), (sg*.014, Y-.070, .728)], .009, .006, '#5E3620', 6, PLASTER, 2) for sg in (-1, 1)]; soft(mb, (0, Y-.075, .665), (.040, .035, .065), '#C08E64', 2.2, 0, 9, 7); [tube(mb, [(sg*.006, Y-.080, .662+.010*q), (sg*(.040+.012*q), Y-.080, .650), (sg*(.082+.014*q), Y-.066, .612-.012*q)], .012, .004, c, 6, PLASTER, 3) for sg in (-1, 1) for q, c in ((0, '#6E3E22'), (-1, '#8E5632'), (1, '#7A4628'))]; soft(mb, (0, Y-.066, .622), (.050, .02, .018), '#7A3A2A', 2, 0, 9, 6)
    for x0, z0, L, a in ((0, -.04, w+.24, 0), (0, h+.04, w+.24, 0)): box(mb, R, (x0, -.06, z0), (L, .10, .13), W_, 0, bev=.03); [spiral(mb, -L*.44+L*.88*i/10, z0, .040, '#A8784E', -.113, .006, 1.7, (-1)**i) for i in range(11)]
    for sx in (-1, 1): box(mb, R, (sx*(w/2+.05), -.06, h/2), (.13, .10, h), W_, 2, bev=.03); [leafcut(mb, sx*(w/2+.05), h*(i+.5)/5, .10, .5*(-1)**i, -.112) for i in range(5)]
    return mb
def antler(mb, R, x, sg, s=1., col='#D9C8A4'):
    P = [Vector((x+sg*s*a, -.06-s*b, s*c)) for a, b, c in ((0, 0, 0), (.09, .06, .06), (.17, .10, .17), (.19, .11, .30), (.13, .10, .42))]; tube(mb, P, .020*s, .008*s, col, 9, PLASTER, 4)
    for i, d in ((1, (.02, .10, .10)), (2, (.13, .05, .10)), (3, (.11, .03, .09))): tube(mb, [P[i], P[i]+Vector((sg*d[0]*.6, -d[1], d[2]*.5))*s, P[i]+Vector((sg*d[0], -d[1]*.9, d[2]*1.2))*s], .014*s, .004*s, col, 7, PLASTER, 3)
def p_antler_hooks(R):
    """Palchi di cervo come attaccapanni, col mantello, la bisaccia, la treccia di corda e il vassoio intrecciato."""
    mb = MB()
    for x in (-.38, .22): soft(mb, (x, -.035, -.09), (.17, .07, .19), '#6E4C36', 2.6, .03, 16, 10, W_PAINT[1]); [antler(mb, R, x+sg*.03, sg, .82) for sg in (-1, 1)]
    cloak(mb, R, -.42, -.02, .50, 1.12, '#4A4640', -.12, '#6E6454')
    with put(mb, .10, -.10, -.30): soft(mb, (0, 0, -.30), (.24, .10, .22), '#8A6038', 3, .06, 16, 10, CLOTH if False else None); soft(mb, (0, -.035, -.20), (.23, .06, .13), '#9A6E44', 3, .05, 14, 8); tube(mb, [(-.10, 0, -.12), (-.03, .02, .16), (.02, .03, .30), (.05, .02, .14), (.10, 0, -.12)], .010, col='#6E4830', n=6, reg=PLASTER, k=3); soft(mb, (0, -.075, -.16), (.03, .02, .03), BRASS, 2, 0, 8, 6)
    [braid(mb, R, x, -.09, -.02, '#C09A5E', .55, .06) for x in (.34,)]; reed_basket(mb, R, 'tray', 0, 0, 0, .01) if False else None
    with put(mb, .52, -.05, -.32, 0, 90): [ring_rod(mb, (0, 0, .004*q), .03+.026*q, .013, R.choice(('#A87C48', '#C09A5E', '#8E6438')), 26) for q in range(6)]
    return mb
def p_rope_shelf(R, w=1.5):
    """Mensola appesa con le corde: forme di formaggio, foglie, secchielli."""
    mb = MB(); [box(mb, R, (0, -.10-.13*i, 0), (w, .125, .045), R.choice(('#6E4C36', '#7E583C')), 0, bev=.014) for i in range(3)]
    for x in (-w*.42, w*.42):
        for y in (-.08, -.36): rope(mb, (x, y, .02), (x*.96, -.05 if y > -.2 else -.10, .82), ROPE, .015, 16); soft(mb, (x, y, -.075), (.05, .05, .06), ROPE, 2, .1, 9, 7)
    for x, y, z, s in ((-.18, -.18, .022, .19), (.02, -.16, .022, .20), (.20, -.20, .022, .17), (-.08, -.18, .135, .17), (.09, -.20, .14, .16), (.0, -.30, .022, .13)): cheese(mb, x, y, z, s); 
    for _ in range(16): p = Vector((R.choice((-.30, .30, .12))+R.uniform(-.06, .06), R.uniform(-.34, -.14), .03)); leaf_to(mb, R, p, p+Vector((R.uniform(-.09, .09), R.uniform(-.09, .02), R.uniform(.0, .06))), ('#7E9A40', '#94AE50', '#6A8436'))
    merge(mb, p_bucket(R, .105, .19), -.53, -.21, .022); merge(mb, p_bucket(R, .085, .15, None, '#7E5638'), .56, -.22, .022); [jar(mb, x, y, .022, '#8A4A30', .13, .055) for x, y in ((.40, -.15), (.42, -.29))]; return mb
def p_carved_chest(R, w=1.40, d=.58, h=.60):
    """Cassapanca nera intagliata a nodi, legata con la corda; sopra lampada a olio, panno, secchiello."""
    mb = MB(); c = '#5E4232'; [box(mb, R, (0, -d/2, h*(i+.5)/3), (w, d, h/3-.006), tuple_hex(c, R.uniform(.92, 1.08)), 0, bev=.014) for i in range(3)]; box(mb, R, (0, -d/2, h+.03), (w+.08, d+.08, .075), '#6E4E3A', 0, bev=.022); [box(mb, R, (sx*(w/2-.03), -d-.005, h/2), (.10, .05, h), '#6E4E3A', 2, bev=.014) for sx in (-1, 1)]; box(mb, R, (0, -d-.005, .04), (w, .05, .09), '#6E4E3A', 0, bev=.014)
    L_ = '#93694A'
    for i in range(5):
        x = -w*.36+w*.72*i/4; [spiral(mb, x+sg*.055, h*.62, .052, L_, -d-.012, .008, 1.7, sg) for sg in (-1, 1)]; [spiral(mb, x+sg*.055, h*.34, .044, L_, -d-.012, .008, 1.6, -sg) for sg in (-1, 1)]; leafcut(mb, x, h*.49, .10, math.pi/2, -d-.006)
    tube(mb, [(-w*.45, -d-.014, h*.82)]+[(-w*.45+w*.9*i/36, -d-.014, h*.82+.018*math.sin(i*1.05)) for i in range(37)], .008, col=L_, n=5, reg=PLASTER, k=1)
    x = -w*.30; tube(mb, [(x, -.01, h*.4), (x, -.01, h+.085), (x, -d-.05, h+.085), (x, -d-.055, h*.35), (x+.02, -d-.06, h*.10)], .018, col=ROPE, n=7, reg=PLASTER, k=4); tube(mb, [(x-.28, -d*.5, h+.085), (x, -d*.45, h+.105), (x+.30, -d*.2, h+.085), (x+.34, -.02, h+.03)], .018, col=ROPE, n=7, reg=PLASTER, k=4); soft(mb, (x, -d*.46, h+.075), (.10, .09, .06), ROPE, 2, .2, 10, 7); [tube(mb, [(x+q, -d-.06, h*.12), (x+q*2.2, -d-.065, .02)], .006, col=ROPE, n=4, reg=PLASTER) for q in (-.02, 0, .02)]
    z = h+.068; turn(mb, [(0, 0, .7), (.07, .004, .8), (.10, .035, 1), (.095, .06, 1), (.07, .05, .7), (0, .042, .5)], '#A8623A', (-.10, -.24, z), PLASTER, 22); wick_flame(mb, -.10, -.24, z+.05, 1.5); tube(mb, [(-.02, -.24, z+.05), (.05, -.24, z+.065)], .022, .014, '#A8623A', 8, PLASTER); [box(mb, R, (.30, -.36, z+.02+.032*i), (.28-.02*i, .20, .034), c_, bev=.012) for i, c_ in enumerate(('#6EA89A', '#E2D6BC', '#5E9A8A'))]; merge(mb, p_bucket(R, .10, .19), .54, -.24, z); rod(mb, (.55, -.24, z+.08), (.66, -.20, z+.32), .012, '#9A6E46', reg=W_PAINT[1]); return mb
def p_low_table(R):
    mb = MB(); w, d, h = .74, .50, .34; [box(mb, R, (0, -d/2+d*(i+.5)/3, h), (w, d/3-.005, .05), R.choice(('#7E583C', '#8A6242')), 0, bev=.014) for i in range(3)]; [pole(mb, R, (sx*w*.42, sy*d*.36, 0), (sx*w*.34, sy*d*.28, h-.02), .034, '#6E4C36') for sx in (-1, 1) for sy in (-1, 1)]; z = h+.026
    for x, y, q in ((-.06, .10, .10), (.12, .12, .07)): jar(mb, x, y, z, '#8A4A30', .10, .055); candle(mb, R, x, y, z+.10, q)
    [bowl(mb, x, y, z, r, c, f) for x, y, r, c, f in ((-.24, -.08, .075, '#7A4A30', None), (.02, -.12, .095, '#8E5C3A', '#C98A3A'), (.26, -.10, .065, '#7A4A30', None))]; spoon(mb, R, .16, -.14, z, 40); return mb
def cracks(mb, R, P, cols=('#2E221A',)): [box(mb, R, (x, y, .004), (w, .018, .004), '#2A1E16', 0 if w > .02 else 1, bev=.001) for x, y, w in P]
def marsh_oldest_house(R):
    rm = Room('marsh_oldest_house'); X, Y, h, zr = 2.8, 2.4, 2.1, 4.3; marsh_deck(rm, R, X, Y, BOG, ('#8A4632', '#7A3E2E'), .24, '#4A3A2E'); E = '#C08250'; wins = (('WallRight', 3.85, 1.0), ('WallFront', .92, 1.0))
    def wall(m, w, g):
        mud(m, R, w, h, E, [q[1:] for q in (('WallRight', 3.0, 1.5, .55, .62), ('WallLeft', .55, 1.35, .5, .6), ('WallFront', 4.6, .72, .5, .42)) if q[0] == g], .62)
        for x, z, r in {'WallBack': ((3.02, 1.10, .09), (4.9, 1.66, .12)), 'WallLeft': ((1.35, 1.76, .10), (2.5, .62, .12), (4.35, 1.6, .10)), 'WallRight': ((.62, .72, .10), (2.45, .80, .12)), 'WallFront': ((3.9, 1.52, .12), (4.5, 1.7, .08))}.get(g, ()): spiral(m, x, z, r, tuple_hex(E, .80), -.056, .010, 2.4, 1 if x < 3 else -1)
    F = shell_in(rm, R, X, Y, h, wall, wins, .14, '#3E7E78', '#6E4C36', '#5E4232', n=(2, 2), w=.60, hh=.62, pcol=SOOT); thatch_in(rm, R, X, Y, h, zr, 'y', SOOT, E, n=6, straw='#9A8058', smoke=.72)
    for g, x, y, sx, sy in (('WallBack', -X, Y, 1, -1), ('WallBack', X, Y, -1, -1), ('WallFront', X, -Y, -1, 1), ('WallFront', -X, -Y, 1, 1)):                                        # tronchi vivi agli angoli
        m = rm.g[g]; p = (x+sx*.10, y+sy*.10); pole(m, R, (p[0], p[1], -.02), (p[0]+sx*.03, p[1]+sy*.03, h+.30), .17, SOOT, .22, .13); tube(m, [(p[0], p[1], h-.75), (p[0]+sx*.22, p[1]+sy*.10, h-.36), (p[0]+sx*.52, p[1]+sy*.16, h-.02)], .075, .05, SOOT, 10, W_PAINT[1], 4, .1); [tube(m, [(p[0], p[1], z), (p[0]+sx*a, p[1]+sy*b, z+.12), (p[0]+sx*a*1.6, p[1]+sy*b*1.4, z+.26)], .035, .010, SOOT, 7, W_PAINT[1], 3) for z, a, b in ((1.05, .05, .12), (1.38, .12, .04))]; moss(rm.g['Base'], R, x+sx*.30, y+sy*.26, .42, .32, 30)
    on_wall(rm, F, 'WallBack', p_box_bed(R), 1.42, out=.05); on_wall(rm, F, 'WallBack', p_wild_man(R), 2.8, h+.18, .06, False); on_wall(rm, F, 'WallBack', p_antler_hooks(R), 3.62, 1.62, .05, False)
    on_wall(rm, F, 'WallBack', p_carved_chest(R), 4.62, out=.08); on_wall(rm, F, 'WallRight', p_rope_shelf(R), 1.55, 1.32, .06, False); on_wall(rm, F, 'WallRight', p_store_rack(R, .95, 1.05, 2, 1), 1.75, out=.06)
    rm.put(p_fire_ring(R), 0, -.02, solid=.76); [rm.put(p_fur_stump(R, c), 1.30*math.cos(a), 1.12*math.sin(a)-.02, math.degrees(a), solid=.42) for a, c in ((.25, '#A8876A'), (1.30, '#C9B08E'), (2.55, '#8E6C52'), (3.65, '#B8987A'), (5.35, '#A07E62'))]
    m = p_low_table(R); rm.put(m, 2.22, -.88, 10)
    m = MB(); box(m, R, (0, -.13, 0), (.95, .24, .045), '#6E4C36', 0, bev=.014); [seg(m, R, (x, -.03, -.24), (x, -.20, -.02), (.04, .05), '#5E4232') for x in (-.34, .34)]; [jar(m, x, -.13, .022, c, q, .05) for x, c, q in ((-.36, '#8A4A30', .15), (-.22, '#6E4230', .11), (-.10, '#A8623A', .13))]; [(turn(m, [(0, 0, .7), (.05, .004, .9), (.055, .02, 1), (0, .012, .7)], '#8A4A30', (x, -.13, .022), PLASTER, 16), candle(m, R, x, -.13, .034, q)) for x, q in ((.10, .07), (.26, .12), (.38, .05))]; on_wall(rm, F, 'WallLeft', m, 2.15, .92, .05, False)
    on_wall(rm, F, 'WallLeft', p_hanging_food(R, 1.15, ('herb', 'herb', 'garlic', 'herb', 'herb', 'herb')), 2.15, 1.72, .06, False); on_wall(rm, F, 'WallLeft', p_bench(R, 1.35, .32, .42, '#6E4C36'), 1.05, out=.30); m = MB(); fleece(m, R, (0, 0, .42), (.62, .36, .08), '#B8987A'); on_wall(rm, F, 'WallLeft', m, .85, out=.30, solid=False)
    b = rm.g['Base']; [moss(b, R, *q) for q in ((.85, .55, .3, .2, 18), (-.82, .50, .3, .2, 18), (-.70, -.70, .34, .2, 20), (.75, -.72, .3, .2, 18), (-2.55, .55, .22, .5, 26), (2.58, .1, .2, .5, 22), (1.0, 2.2, .5, .2, 22))]
    rm.put(p_mat(R, .95, .62, '#A8804E', '#8A6238', 0), -1.75, -1.35, 12, .003, solid=False); m = MB(); reed_basket(m, R, 'bowl', 0, 0, 0, 1.7); [fleece(m, R, (x, y, .13), (.22, .18, .10), '#E2D6BC') for x, y in ((-.06, .03), (.08, -.03))]; rm.put(m, -1.55, -1.75, 20); clippings(b, R, -1.25, -.7, -2.0, -1.6, 26, ('#A87C52', '#8E6440', '#C09A6A'))
    on_wall(rm, F, 'WallFront', p_logs(R, .8, 3), 4.75, out=.02); on_wall(rm, F, 'WallBack', p_big_jar(R, .62, .22, '#7A4630'), 3.62, out=.34); on_wall(rm, F, 'WallFront', p_traps(R), 1.0, out=.45)
    rm.light('omni', (0, -.02, .75), '#FF8A3A', 2.9, 5.6, True); rm.light('omni', (-2.45, -.15, 1.22), '#FFB45E', 1.1, 3.2, True); rm.light('omni', (1.75, 2.0, .95), '#FFB45E', .9, 2.8, True); rm.light('omni', (1.95, -.95, .72), '#FFB45E', .8, 2.6, True); rm.light('omni', (-.95, 1.9, 1.55), '#FFB45E', .6, 1.8); rm.light('omni', (0, .6, 3.0), '#FF9A4A', .7, 4.0)
    rm.exits += [dict(to='outside', at=[.14, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.14, .05, Y-.62], cam='corner', sky=2.2); return rm
# ---------- casa del pescatore
SEA_ = ('#3E6E86', '#4A7A92', '#35627A', '#44748C', '#527F94'); CHALK = '#E4DFD2'
def p_high_bunk(R, L=1.98, w=.88, cols=('#4E7EA0', '#E6E0D0', '#6E9AB4', '#DCD6C6')):
    """Cuccetta alta su sei cassetti, sponda sagomata, coperta a quadri. Lungo la parete, testata a destra."""
    mb = MB(); c = '#8E5E3A'; z = .86; box(mb, R, (0, -w/2, z/2+.03), (L-.04, w-.05, z-.08), '#7A4E30', 0)
    for i in range(3):
        for j in range(2):
            x, q = -L/2+.05+(L-.1)*(i+.5)/3, .10+(z-.16)*(j+.5)/2; box(mb, R, (x, -w-.004, q), ((L-.1)/3-.035, .045, (z-.16)/2-.035), tuple_hex(c, R.uniform(.92, 1.1)), 0, bev=.012); box(mb, R, (x, -w-.022, q), ((L-.1)/3-.12, .02, (z-.16)/2-.12), tuple_hex(c, .86), 0, bev=.008); turn_y_at(mb, (x, -w-.045, q), .026, .035, BRASS)
    box(mb, R, (0, -w-.005, .055), (L, .07, .08), c, 0); box(mb, R, (0, -w-.005, z), (L+.02, .07, .07), c, 0, bev=.016)
    for sx, H in ((-1, 1.22), (1, 1.38)): [box(mb, R, (sx*(L/2-.02), -w*(j+.5)/4, (H-.10*(j == 3))/2), (.05, w/4-.005, H-.10*(j == 3)), tuple_hex(c, R.uniform(.9, 1.08)), 2) for j in range(4)]; tube(mb, [(sx*(L/2-.02), -.02, H+.02), (sx*(L/2-.02), -w*.6, H+.02), (sx*(L/2-.02), -w-.01, H-.14)], .032, col='#9A6A42', n=9, reg=W_PAINT[1], k=4)
    curve_seg(mb, R, (-L/2, -w-.005, z+.32), (-L/2+.10, -w-.005, z+.05), (-L/2+.55, -w-.005, z+.03), (.06, .05), c); soft(mb, (0, -w/2, z-.02), (L-.10, w-.06, .20), '#EFE6D2', 5, .03, 26, 10)
    with put(mb, L/2-.12, -w/2, 0, -90): quilt(mb, w-.14, L*.60, z+.17, cols, (10, 14), -.50, .13); soft(mb, (0, -.56, z+.17), (w-.10, .26, .07), '#6EA8A0', 3, .08, 20, 9)
    with put(mb, L/2-.08, -w/2, 0, -90): cushion(mb, (0, -.26, z+.25), .56, '#EFE8D8', -50, 5, .18)
    return mb
def p_rope_table(R, w=.98, d=.62, h=.74, top=1.95):
    """Tavolo ribaltabile appeso alla parete con due corde."""
    mb = MB(); [box(mb, R, (0, -.06-(d-.06)*(i+.5)/4, h), (w, (d-.06)/4-.004, .045), R.choice(('#8E8A7E', '#7E8A8E', '#A09480', '#6E828A')), 0, bev=.012) for i in range(4)]; [box(mb, R, (x, -d/2, h-.045), (.06, d-.08, .05), '#7E5A3C', 1) for x in (-w*.36, w*.36)]; box(mb, R, (0, -.04, h-.02), (w+.06, .07, .09), CHALK, 0)
    for sx in (-1, 1): p = Vector((sx*(w/2-.05), -d+.06, h+.02)); rope(mb, p, (sx*(w/2-.05), -.05, top), ROPE, .013, 22); lash(mb, p+Vector((0, 0, .06)), .020, (0, .4, .9), 5, .009); soft(mb, (p.x, p.y, h-.075), (.055, .055, .05), ROPE, 2, .1, 10, 7); rod(mb, (p.x, 0, top), (p.x, -.08, top), .014)
    z = h+.024; bowl(mb, -.26, -.30, z, .085, '#9A6038', '#C98A3A'); [box(mb, R, (x, y, z+.003), (.24, .17, .004), c, bev=.001, rot=Matrix.Rotation(a, 4, 'Z')) for x, y, a, c in ((.10, -.34, .2, '#EADFC4'), (.22, -.26, -.3, '#E2D3B0'))]; knife(mb, R, .02, -.46, z, 25); clay_mug(mb, R, .34, -.44, z, '#5E93A8', 40); return mb
def p_lure_row(R, w=1.15):
    """Esche a pesciolino di legno dipinto, in fila su una stecca con i ganci."""
    mb = MB(); box(mb, R, (0, -.03, 0), (w, .04, .075), '#8E5E3A', 0, bev=.012); C = ('#B8402E', '#D98A3A', '#E2B84A', '#6E9A4A', '#4E86A8', '#3E5E92', '#D9D2BE', '#8E5A86', '#C9683A')
    for i, c in enumerate(C):
        x = -w*.44+w*.88*i/(len(C)-1); l = R.uniform(.15, .21); rod(mb, (x, -.05, 0), (x, -.075, .01), .006, BRASS, n=6)
        with put(mb, x, -.075, -.035, 0, 0, R.uniform(-4, 4)):
            soft(mb, (0, 0, -l), (.052, .034, l), c, 2.2, .02, 14, 12); soft(mb, (0, -.004, -l*.62), (.046, .034, l*.30), tuple_hex(c, 1.35), 2.2, 0, 12, 8); both(mb, [(-.004, 0, -l+.01), (-.034, 0, -l-.055), (0, 0, -l-.030), (.034, 0, -l-.055), (.004, 0, -l+.01)], [(0, 1, 2, 3, 4)], [uv(PLASTER, .4, .4)]*5, [tuple(q*.85 for q in hx(c))]*5)
            [soft(mb, (sg*.013, -.015, -.040), (.012, .008, .012), '#F0E8D4', 2, 0, 7, 5) for sg in (-1, 1)]; ring_rod(mb, (0, 0, .008), .010, .003, BRASS, 10, 'y'); tube(mb, [(0, 0, -l*.7), (0, -.025, -l*.75), (.0, -.028, -l*.62)], .003, col=IRONC, n=4, reg=PLASTER)
    return mb
def oilskin(mb, R, x, L=1.05, w=.46, col='#D9A828'):
    coat(mb, R, x, col, L, w); [soft(mb, (x, -.155-.012*i, -.30-.19*i), (.026, .012, .026), '#6E4A20', 2, 0, 9, 6) for i in range(4)]; soft(mb, (x, -.10, -.16), (.25, .11, .20), tuple_hex(col, .95), 2.4, .06, 16, 10); [soft(mb, (x+sg*.12, -.150, -.72), (.12, .02, .11), tuple_hex(col, .88), 4, .03, 12, 8) for sg in (-1, 1)]
def p_net_lantern(R, drop=1.0):
    """Lanterna dentro una reticella a goccia."""
    mb = MB(); rod(mb, (0, 0, 0), (0, 0, -drop+.45), .009, ROPE, reg=PLASTER); lamp(mb, R, 0, 0, -drop+.40, 1.15); n, k = 14, 9; pr = lambda t: .17*math.sin(math.pi*(.06+.86*t))**.7*(1 if t < .75 else 1)
    f = lambda i, j: (lambda t, a: Vector((pr(t)*math.cos(a), pr(t)*math.sin(a), -drop+.46-.72*t)))(j/k, 6.2832*(i+.5*(j % 2))/n)
    for i in range(n): [tube(mb, [f(i, j), f(i+(d if j % 2 else d-1), j+1)], .0038, col='#A89468', n=4, reg=PLASTER, k=1, caps=False) for j in range(k) for d in (0, 1)]
    soft(mb, (0, 0, -drop+.44), (.05, .05, .06), ROPE, 2, .1, 9, 7); [tube(mb, [(0, 0, -drop-.25), (R.uniform(-.04, .04), R.uniform(-.04, .04), -drop-.38)], .005, col='#A89468', n=4, reg=PLASTER) for _ in range(7)]; mb.hung = True; return mb
def p_tin_tub(R, r=.32, h=.26):
    mb = MB(); turn(mb, [(0, 0, .5), (r*.80, 0, .6), (r*.84, .03, .9), (r*.86, .05, .7), (r*.93, h*.55, 1), (r*.95, h*.60, .75), (r*.97, h*.65, 1), (r*1.02, h, 1), (r*1.06, h+.012, 1.1), (r*1.0, h+.01, .8), (r*.80, .03, .5), (0, .025, .45)], '#8E9AA0', reg=PLASTER, n=34, sm=1); turn(mb, [(r*.93, h*.62, .9), (0, h*.625, 1)], '#7EA0A8', reg=PLASTER, n=24)
    for s_ in (-1, 1): tube(mb, [(s_*r*1.0, -.08, h*.78), (s_*(r+.08), -.06, h*.86), (s_*(r+.08), .06, h*.86), (s_*r*1.0, .08, h*.78)], .012, col='#6E7A80', n=7, reg=PLASTER, k=3)
    return mb
def p_rods(R, L=2.6, k=6):
    """Canne da pesca posate sulle catene del tetto, con lenze e sugheri."""
    mb = MB()
    for i in range(k):
        y, z = -.22+.09*i, .02*(i % 2); s_ = (-1)**i; tube(mb, [(-L/2*s_, y, z), (0, y+.02, z+.01), (L*.46*s_, y+R.uniform(-.05, .05), z+.02)], .016, .005, R.choice(('#C09A5E', '#A87C48', '#8E6438')), 7, W_PAINT[1], 5); [ring_rod(mb, (L*q*s_, y, z-.012), .010, .002, BRASS, 8, 'x') if False else None for q in (0,)]; soft(mb, (-L*.40*s_, y, z-.022), (.24, .042, .042), '#C9A878', 3, .0, 10, 7)
        x = L*.42*s_; l = R.uniform(.25, .55); rod(mb, (x, y, z), (x, y, z-l), .0022, '#D9D0B8', n=3); soft(mb, (x, y, z-l-.05), (.035, .035, .055), R.choice(('#B8402E', '#E2B84A', '#4E86A8')), 2, 0, 10, 8)
    return mb
def p_sling_bench(R, w=1.35):
    """Cassa-panca con sopra il telo a righe appeso alle corde."""
    mb = MB(); d = .46; box(mb, R, (0, -d/2, .21), (w, d, .38), '#7A5236', 0); [box(mb, R, (-w/2+w*(i+.5)/3, -d-.006, .21), (w/3-.05, .03, .27), '#8E6244', 0, bev=.010) for i in range(3)]; [box(mb, R, (0, -d*(i+.5)/3, .43), (w+.05, d/3+.002, .045), R.choice(('#8E6244', '#9A6C4A')), 0, bev=.012) for i in range(3)]
    f = lambda u, v: Vector((w*.94*(u-.5), -.10-.42*v+.03*math.sin(u*9), .46+.44*abs(2*u-1)**1.7*(1-.42*v)+.03*math.sin(v*5+u*4)-.10*v*(1-abs(2*u-1)))); N = 13
    for i in range(N):
        with tint(mb, ('#E9E3D4', '#4E90A8')[i % 2]):
            both_sheet(mb, lambda u, v: f((i+u)/N, v), 4, 12)
    for s_ in (0, 1): p = f(s_, .1); q = f(s_, .9); [tube(mb, [r, Vector(((2*s_-1)*(w/2+.02), -.02, 1.02))], .009, col=ROPE, n=6, reg=PLASTER, k=1) for r in (p, (p+q)/2, q)]; tube(mb, [p, q], .018, col='#9A6C4A', n=8, reg=W_PAINT[1])
    mb.s = getattr(mb, 's', None) or None; return mb
def p_gear_hammock(R, L=1.9):
    """Amaca di rete tesa in alto fra due corde: tiene galleggianti, gomitoli e una coperta."""
    mb = MB(); w = .74; f = lambda u, v: Vector((L*(u-.5), w*(v-.5)*(.22+.78*math.sin(math.pi*u)), -.44*math.sin(math.pi*u)+.30*(2*v-1)**2*math.sin(math.pi*u))); n, k = 30, 14
    for i in range(n):
        for s_ in (0, 1): tube(mb, [f(min(1, (i+((j+s_+i) % 2))/n), j/k) for j in range(k+1)], .0055, col='#D2BC90', n=4, reg=PLASTER, k=1, caps=False)
    for v in (0, 1): tube(mb, [f(i/16, v) for i in range(17)], .013, col='#A8844E', n=7, reg=PLASTER, k=1)
    for u, s_ in ((0, -1), (1, 1)): rod(mb, tuple(f(u, 0)+Vector((0, -.12, 0))), tuple(f(u, 1)+Vector((0, .12, 0))), .018, '#8E5E3A', reg=W_PAINT[1]); [tube(mb, [f(u, v), Vector((s_*(L/2+.22), 0, .20))], .007, col=ROPE, n=5, reg=PLASTER, k=1) for v in (0, .33, .67, 1)]; ring_rod(mb, (s_*(L/2+.23), 0, .21), .030, .008, IRONC, 14, 'x')
    for x, y, q, c in ((-.42, .02, .10, '#B8402E'), (-.24, -.09, .085, '#E2B84A'), (-.20, .10, .095, '#4E86A8'), (.0, .0, .11, '#C9A878'), (.44, .06, .085, '#B8402E'), (.50, -.07, .075, '#E9E0CC')): soft(mb, (x, y, -.44*math.cos(math.pi*x/L)+q*.95), (q, q, q), c, 2, .02, 16, 11); tube(mb, [(x, y, -.44*math.cos(math.pi*x/L)+q*1.9), (x+.03, y, -.44*math.cos(math.pi*x/L)+q*2.25)], .010, col=ROPE, n=6, reg=PLASTER)
    for i, c in enumerate(('#4E7E98', '#E9E0CC', '#4E7E98')): soft(mb, (.23, .0, -.30+.065*i), (.17-.01*i, .15, .038), c, 3, .03, 16, 8)
    return mb
def p_wall_net(R, w=1.5, H=1.15):
    """Rete da pesca appesa al muro a festoni, con sugheri, piombi e una lanterna di vetro impigliata."""
    mb = MB(); f = lambda u, v: Vector((w*(u-.5)*(1-.10*v), -.05-.05*abs(math.sin(u*9))*v-.03*math.sin(v*7+u*3), -.13*math.sin(math.pi*((u*3) % 1))*(1-v*.5)-H*v*(.70+.30*math.sin(math.pi*u)))); n, k = 28, 18
    for i in range(n):
        for s_ in (0, 1): tube(mb, [f(min(1, (i+((j+s_+i) % 2))/n), j/k) for j in range(k+1)], .0046, col='#C9B284', n=4, reg=PLASTER, k=1, caps=False)
    tube(mb, [f(i/30, 0) for i in range(31)], .011, col=ROPE, n=6, reg=PLASTER, k=1); tube(mb, [f(i/30, 1) for i in range(31)], .010, col=ROPE, n=6, reg=PLASTER, k=1)
    for i in range(4): p = f(min(.999, i/3), 0); rod(mb, (p.x, 0, .01), (p.x, -.09, .025), .012, '#8E5E3A', reg=W_PAINT[1])
    for i in range(13): p = f((i+.5)/13, 0); soft(mb, (p.x, p.y-.012, p.z), (.030, .030, .040), ('#C9A878', '#B8402E', '#C9A878')[i % 3], 2, .03, 10, 8)
    for i in range(12): p = f((i+.5)/12, 1); soft(mb, (p.x, p.y, p.z-.012), (.016, .016, .024), '#6E7276', 2, 0, 8, 6)
    for u, v, q, c in ((.30, .55, .085, '#5E9AA8'), (.66, .42, .07, '#7EAA8E')): p = f(u, v); soft(mb, (p.x, p.y-q*.8, p.z), (q, q, q), c, 2, 0, 18, 12); [ring_rod(mb, (p.x, p.y-q*.8, p.z), q*1.02, .004, ROPE, 20, a) for a in ('x', 'y')]
    return mb
def marsh_fisher_cabin(R):
    rm = Room('marsh_fisher_cabin'); X, Y, h, zr = 2.2, 2.1, 2.1, 4.0; marsh_deck(rm, R, X, Y, ('#8A7A6A', '#7E8088', '#96806A', '#74808A', '#8E7058'), ('#6E8494', '#A8704A'), .20, '#6E5844'); wins = (('WallLeft', 1.15, .98), ('WallRight', 2.35, 1.08), ('WallFront', .90, 1.0))
    def wall(m, w, g): wall_planks_in(m, R, w, h, SEA_, pw=.17); box(m, R, (w/2, -.055, .07), (w, .05, .14), CHALK, 0, bev=.012)
    F = shell_in(rm, R, X, Y, h, wall, wins, .24, '#B8503A', CHALK, '#5E93A8', n=(2, 2), curtains=None, w=.70, hh=.78, pcol=CHALK); thatch_in(rm, R, X, Y, h, zr, 'y', '#8A6244', boards=SEA_[0], n=6)
    m = rm.g['WallLeft']; x, y, rz, W = F['WallLeft']
    with put(m, x, y, 0, rz):
        with put(m, 1.15, 0, .98): rod(m, (-.62, -.17, .92), (.62, -.17, .92), .014, '#8E5E3A', reg=W_PAINT[1]); [ring_rod(m, (-.56+.11*i, -.17, .915), .022, .004, BRASS, 10, 'x') for i in range(11) if i < 5 or i > 7]
        for s_ in (-1, 1):                                                                          # tende a quadretti
            f = lambda u, v: Vector((1.15+s_*(.55-.42*u*(1-.62*math.sin(min(1, v*1.15)*math.pi)*.75)), -.17-.030*math.sin(u*24), 1.88-.98*v)); C1, C2, C3 = ('#B8402E', '#E9E0CC', '#D08A74')
            for i in range(8):
                for j in range(16): 
                    with tint(m, C1 if (i+j) % 2 == 0 and i % 2 == 0 else C2 if (i % 2 and j % 2) else C3): both_sheet(m, lambda u, v: f((i+u)/8, (j+v)/16), 3, 1)
    m = rm.g['Ceiling']; [pole(m, R, (-X-.05, y, h+.06), (X+.05, y, h+.05), .075, CHALK, .06) for y in (-.75, .75)]; r_ = p_rods(R); r_.hung = True; rm.put(r_, -.35, .35, 86, h+.62, 'Ceiling', False); [rod(m, (x, y, h+.62), (x, y, h+1.0), .008, ROPE, reg=PLASTER) for x, y in ((-.4, -.6), (-.3, 1.1))]
    on_wall(rm, F, 'WallBack', p_high_bunk(R), 1.10, out=.04); on_wall(rm, F, 'WallBack', p_lure_row(R), 1.25, 1.86, .06, False); s = p_iron_stove(R, 3.6); s.c = [tuple(q*.55 for q in c) if max(c)-min(c) < .06 and max(c) < .5 else c for c in s.c]; rm.put(s, 1.42, 1.52, 0); m = MB(); turn_y_at(m, (0, 0, 0), .19, .03, '#4A4644'); rod(m, (0, 0, 0), (.10, -.36, .02), .012, '#4A4644'); 
    m = MB(); kettle(m, R, -.10, .06, 0, '#8E9AA0'); turn(m, [(0, 0, .7), (.12, .004, .8), (.15, .035, 1), (.14, .035, .8), (.115, .010, .5), (0, .008, .45)], '#4A4644', (.13, -.12, 0), PLASTER, 24); rod(m, (.24, -.20, .03), (.42, -.34, .06), .013, '#4A4644'); [soft(m, (.13+dx, -.12+dy, .012), (.15, .05, .03), '#B8844A', 2.2, .06, 12, 7) for dx, dy in ((0, -.03), (.0, .035))]; rm.put(m, 1.42, 1.52, 0, .715, 'WallBack', False)
    on_wall(rm, F, 'WallBack', p_shelf(R, 1.5, 1, .26, .4, '#8E5E3A', fill_bottles), 1.45, h+.26, .04, False); on_wall(rm, F, 'WallBack', p_shelf(R, 1.05, 1, .26, .4, '#8E5E3A', fill_pots(('#6E98B0', '#E0D6BE', '#8E5E3A'))), 3.35, h+.22, .04, False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 2.62, 1.78, .05, False)
    on_wall(rm, F, 'WallLeft', p_rope_table(R), 1.15, out=.02); [rm.put(p_stool(R, .16, .44, c), x, y, a) for c, x, y, a in (('#9A6238', -1.22, -.62, 10), ('#8E5E3A', -1.12, -1.22, 40))]; m = MB(); lamp(m, R, .12, -.14, .25, .8); plant(m, R, -.18, -.14, 0, .5); on_wall(rm, F, 'WallLeft', m, 1.15, 1.0, .05, False)
    on_wall(rm, F, 'WallLeft', p_tool_rail(R, ('blade', 'saw', 'blade', 'mallet'), .85, .30), 2.60, 1.70, .05, False); rm.put(p_bucket(R, .14, .24), -1.95, -1.80); on_wall(rm, F, 'WallFront', p_rope_coils(R), 3.35, 1.55, .06, False); on_wall(rm, F, 'WallFront', p_traps(R), 3.45, out=.42)
    m = MB(); [rod(m, (x, -.03, 0), (x, -.12, .02), .012, '#8E5E3A', reg=W_PAINT[1]) for x in (-.16, .20)]; box(m, R, (0, -.03, 0), (.62, .04, .09), '#8E5E3A', 0, bev=.012); oilskin(m, R, -.12); coat(m, R, .22, '#5E6E7A', .82, .34); on_wall(rm, F, 'WallRight', m, 1.20, 1.80, .06, False)
    on_wall(rm, F, 'WallRight', p_fiddle(R), 3.42, 1.72, .06, False); on_wall(rm, F, 'WallRight', p_sling_bench(R), 2.62, out=.06); on_wall(rm, F, 'WallRight', p_shelf(R, .8, 1, .22, .3, '#8E5E3A', fill_linen), 3.55, 1.95, .04, False)
    m = p_barrel(R, .23, .50); [soft(m, (R.gauss(0, .08), R.gauss(0, .08), .47), (.026, .02, .020), R.choice(('#D9B25A', '#E6C46E', '#C49A46')), 2, .1, 6, 4) for _ in range(150)]; rm.put(m, 1.72, -1.68); m = MB(); [boots(m, R, x, 0, 0, c, a) for x, c, a in ((0, '#5E4030', 5), (.26, '#6E4A34', -8))]; rm.put(m, 1.05, -1.90, 180)
    rm.put(p_tin_tub(R), .82, .55, 20); rm.put(p_striped(R, 1.05, .68, ('#4E7E98', '#8E5048', '#6E98A8', '#B8885E', '#3E6680')), .10, -.55, 8, .003, solid=False); rm.put(p_striped(R, .8, .55, ('#5E8EA8', '#A85A48', '#7EA4B4')), .35, 1.22, -6, .003, solid=False)
    b = rm.g['Base']; [tube(b, [(cx+r*(1-.04*i/8)*math.cos(i*.7), cy+r*(1-.04*i/8)*math.sin(i*.7), .015+.004*(i // 9)) for i in range(27)], .011, col=ROPE, n=6, reg=PLASTER, k=1) for cx, cy, r in ((.38, .82, .12), (-.55, -1.55, .13), (1.25, -.95, .12))]
    [rm.put(p_net_lantern(R, q), x, y, 0, z, 'Ceiling', False) for q, x, y, z in ((1.0, 1.72, -1.55, h+.05), (.95, .55, .75, h+.02))]; rm.put(p_gear_hammock(R), -1.62, -.95, 90, 1.98, 'WallLeft', False); on_wall(rm, F, 'WallBack', p_wall_net(R, 1.25, .95), 3.42, 1.92, .05, False)
    rm.light('omni', (1.42, .95, .48), '#FF8A3A', 1.2, 3.4, True); rm.light('omni', (.55, .75, 1.32), '#FFB45E', 1.15, 4.2); rm.light('omni', (1.60, -1.45, 1.30), '#FFB45E', .8, 3.4); rm.light('omni', (-1.85, -.82, 1.32), '#FFB45E', .8, 3.0); rm.light('omni', (.42, 1.75, 1.62), '#FFB45E', .5, 2.8)
    rm.exits += [dict(to='outside', at=[.24, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.24, .05, Y-.62], cam='corner', sky=2.4); return rm
def both_sheet(mb, f, a, b, q=.004):
    """Telo a due facce: ogni faccia sta dalla parte della sua normale, cosi' il contorno dell'altra resta nascosto."""
    def N(u, v): e = .01; u, v = min(u, 1-e), min(v, 1-e); return (f(u+e, v)-f(u, v)).cross(f(u, v+e)-f(u, v)).normalized()
    for fl in (False, True): sheet(mb, lambda u, v: f(u, v)+N(u, v)*(-q if fl else q), a, b, PLASTER, 1., lambda u, v: (.3+.2*u, .3+.2*v), flip=fl)
# ---------- casa del ciabattino
def last(mb, R, x, z, s=1., a=0., col='#C08A54', y=-.06):
    """Forma da scarpa di legno appesa per il collo."""
    with put(mb, x, y, z, 0, 0, a): soft(mb, (0, -.012, -.255*s), (.082*s, .060*s, .17*s), col, 2.5, .02, 16, 12, W_PAINT[1]); soft(mb, (0, 0, -.165*s), (.066*s, .066*s, .175*s), tuple_hex(col, .95), 2.6, .02, 14, 10, W_PAINT[1]); turn(mb, [(.024*s, 0, .9), (.022*s, .012*s, 1), (0, .013*s, 1)], '#E2BC84', (0, 0, .0), ENDS[0], 12); rod(mb, (0, .05, .01), (0, -.03, .02), .005, IRONC, n=5)
def boot(mb, R, x, y, z, s=1., col='#6E4430', a=0., tall=1.):
    """Stivale vero: gambale con pieghe, collo, punta tonda, suola e tacco, cuciture."""
    with put(mb, x, y, z, a, 0, 0, s):
        H = .30*tall; P = [(0, .035, .0), (0, .0, .06), (0, -.005, .12), (0, .0, .12+H*.5), (0, .0, .12+H)]; f = lambda u, v: (lambda t, q: Vector(((.052+.012*q+.004*math.sin(q*22))*math.cos(t), (.058+.012*q+.004*math.sin(q*22+1))*math.sin(t)+.01, .07+(H+.05)*q)))(6.2832*u, v)
        with tint(mb, col): sheet(mb, f, 22, 14, PLASTER, lambda u, v: .82+.18*math.sin(v*22+.5)**2, lambda u, v: (.2+.4*u, .2+.5*v)); sheet(mb, lambda u, v: f(u, 1-v*.35)*.985+Vector((0, 0, .002)), 22, 3, PLASTER, .42, lambda u, v: (.3, .3), flip=True)
        soft(mb, (0, -.075, .018), (.108, .245, .095), col, 2.6, .02, 20, 11); soft(mb, (0, .025, .018), (.108, .13, .12), tuple_hex(col, .94), 2.8, .02, 16, 10); soft(mb, (0, -.075, .0), (.120, .262, .028), '#3E2A20', 4, 0, 20, 6); box(mb, R, (0, .055, -.012), (.095, .075, .035), '#3A281E', bev=.008); ring_rod(mb, (0, .01, .12+H-.004), .066, .008, tuple_hex(col, 1.2), 20)
        [tube(mb, [(-.036, -.055-.006*i, .105-.014*i), (.036, -.062-.006*i, .108-.014*i)], .0042, col='#D9B88A', n=4, reg=PLASTER) for i in range(4)]
def p_last_wall(R, w=1.9):
    mb = MB()
    for j in range(3):
        n = 11-j; box(mb, R, (0, -.02, .02-.30*j), (w, .03, .045), '#8A5E3A', 0, bev=.008); [last(mb, R, -w*.46+w*.92*i/(n-1), .01-.30*j, R.uniform(.88, 1.06), R.uniform(-7, 7), R.choice(('#C08A54', '#B07A46', '#CE9C66', '#A06C3E'))) for i in range(n)]
    return mb
def p_cobbler_bench(R, w=2.05, d=.66, h=.80):
    """Banco del ciabattino: stivale gigante dell'insegna, attrezzi, pelli, colla, cassetti ottanio, ripiano pieno."""
    mb = MB(); [box(mb, R, (0, -d*(i+.5)/4, h), (w, d/4-.004, .065), R.choice(('#A8743E', '#B8824A', '#9A6838')), 0, bev=.016) for i in range(4)]; [box(mb, R, (sx*(w/2-.07), y, h/2-.02), (.10, .10, h-.04), '#7E5634', 2, bev=.018) for sx in (-1, 1) for y in (-.08, -d+.08)]; box(mb, R, (-.30, -d/2, .20), (w*.66, d-.12, .035), '#8E6240', 0)
    x = w/2-.36; box(mb, R, (x, -d/2, .44), (.40, d-.08, .62), '#7E5634', 2); [(box(mb, R, (x, -d+.030, .24+.20*j), (.34, .03, .17), '#4E8E88', 0, bev=.010), turn_y_at(mb, (x, -d+.005, .24+.20*j), .018, .03, BRASS)) for j in range(3)]; z = h+.034
    boot(mb, R, -w*.24, -.24, z+.03, 2.0, '#6E4630', 62, 1.05); boot(mb, R, -w*.05, -.42, z+.012, .85, '#4E7A6E', 100, .5)
    for q, c, a in ((.12, '#A8623A', 8), (.13, '#8E4A30', -14)): tile(mb, R, [(q+.30*math.cos(t)*(1+.2*math.sin(3*t+a)), -.38+.15*math.sin(t)*(1+.25*math.cos(2*t+a))) for t in (6.2832*i/18 for i in range(18))], c, PLASTER, z+.010+.006*(a > 0), .004, .010)
    for x, y, a in ((.30, -.50, 20), (.44, -.46, -10), (.02, -.56, 70), (.56, -.52, 35)):
        with put(mb, x, y, z+.022, a): hammer(mb, R, .22, .62)
    [knife(mb, R, .60+.05*i, -.30, z, 80+8*i) for i in range(3)]; bottle(mb, -w*.44, -.50, z, '#E2DCCB', .15, .034); [jar(mb, xx, yy, z, c, .09, .042) for xx, yy, c in ((-w*.40, -.38, '#8A4A30'), (.80, -.18, '#5E8A7A'), (.70, -.14, '#C9A050'))]; [candle(mb, R, xx, -.14, z, q) for xx, q in ((.42, .11), (.52, .15))]; spool(mb, R, .28, -.16, z, '#C9A050', .8); spool(mb, R, .18, -.14, z, '#B8503A', .7)
    [boots(mb, R, -.82+.30*i, -d*.55, .22, c, 10*i) for i, c in enumerate(('#6E4430', '#8A5A34', '#4E3A30'))]; box(mb, R, (.05, -d*.5, .30), (.26, .30, .16), '#5E8A7A', bev=.012); [boot(mb, R, -.75+.26*i, -d*.55, .015, .8, c, 185) for i, c in enumerate(('#7E5038', '#5E4436', '#9A6238'))]; return mb
def p_boot_rack(R, w=.92, n=4):
    mb = MB(); H = 1.45; [box(mb, R, (sx*w/2, -.14, H/2), (.045, .28, H), '#8E6240', 2, bev=.012) for sx in (-1, 1)]
    for j in range(n): z = .10+j*.36; box(mb, R, (0, -.14, z), (w, .27, .035), '#9A6C44', 0, bev=.010); [boot(mb, R, -w*.36+w*.72*i/3, -.12, z+.045, .74, R.choice(('#6E4430', '#8A5638', '#4E3A32', '#9A6A40', '#7A4A3E', '#5E6A5A')), R.uniform(-6, 6), .62) for i in range(4)]
    return mb
def p_hide_rolls(R):
    mb = p_barrel(R, .22, .42); 
    for i, (x, y, L, c) in enumerate(((-.07, .05, 1.15, '#B87A46'), (.07, .06, 1.28, '#A0623A'), (.0, -.07, 1.02, '#8E5230'), (.10, -.05, .90, '#5E8A7A'))):
        a = Vector((x, y, .10)); b = a+Vector((x*1.3, y*1.1, L)); r = .062; tube(mb, [a, b], r, col=c, n=16, reg=PLASTER); d = (b-a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); tube(mb, [b+d*.004+(u*math.cos(t)+v*math.sin(t))*r*(1-t/20) for t in (i_*.6 for i_ in range(30))], .0045, col=tuple_hex(c, .66), n=4, reg=PLASTER, k=1)
    return mb
def hide_scrap(mb, R, x, y, s, col, a=0., z=.004):
    """Ritaglio di pelle sul pavimento: sagoma di pelle con le zampe, orlo appena sollevato."""
    n = 40; J = [1+.42*math.cos(4*t+.5)*(.6+.4*math.sin(t))+.18*math.sin(7*t+s*9) for t in (6.2832*i/n for i in range(n))]; f = lambda u, v: (lambda t, q: Vector((x+s*q*J[int(u*n) % n]*math.cos(t+a), y+s*.72*q*J[int(u*n) % n]*math.sin(t+a), z+.010*q**4*(1+math.sin(3*t)))))(6.2832*u, 1-v)
    with tint(mb, col): sheet(mb, f, n, 4, PLASTER, lambda u, v: .92+.10*math.sin(u*31+v*4), lambda u, v: (.5+.4*(1-v)*math.cos(6.2832*u), .5+.4*(1-v)*math.sin(6.2832*u)))
def p_cloth_screen(R, w=1.1):
    """Asta con teli e strisce di pelle colorata."""
    mb = MB(); H = 1.62; [pole(mb, R, (sx*w/2, 0, 0), (sx*w/2, 0, H+.05), .032, '#9A6C44') for sx in (-1, 1)]; [box(mb, R, (sx*w/2, 0, .025), (.07, .42, .05), '#8E6240', 1) for sx in (-1, 1)]; pole(mb, R, (-w/2-.08, 0, H), (w/2+.08, 0, H), .022, '#B08A5A'); C = ('#A84432', '#4E8E98', '#D9A848', '#E6DCC6', '#6E4430', '#8E5A86', '#B8683A', '#5E8A5A'); n = len(C)
    for i, c in enumerate(C):
        L = R.uniform(.75, 1.35); x0 = -w*.46+w*.92*i/n; W = w*.92/n*1.12; f = lambda u, v: Vector((x0+W*u, -.026-.020*math.sin(u*7+i)*(.3+v), H+.02-L*v-.02*math.sin(u*9+i)*(v > .97)))
        with tint(mb, c): both_sheet(mb, f, 6, 12)
        ring_rod(mb, (x0+W/2, 0, H), .030, .006, BRASS, 12, 'x')
    return mb
def marsh_cobbler_cabin(R):
    rm = Room('marsh_cobbler_cabin'); X, Y, h, zr = 2.2, 2.1, 2.1, 4.0; marsh_deck(rm, R, X, Y, ('#A08A70', '#937C64', '#AC967A', '#8A745C'), ('#7E8A8A',), .24, '#7A6248'); wins = (('WallRight', 2.55, 1.02), ('WallLeft', 1.25, 1.0), ('WallFront', .90, 1.0)); P = '#8A6488'
    def wall(m, w, g):
        mud(m, R, w, h, P, [q[1:] for q in (('WallBack', 3.0, 1.74, .55, .42), ('WallRight', .55, 1.76, .55, .40), ('WallLeft', 3.85, 1.72, .46, .5)) if q[0] == g])
        N = 5; [box(m, R, (w/2, -.060, .09+.165*i), (w, .035, .160), R.choice(('#C08A4E', '#B07C44', '#CC985A')), 0, bev=.010) for i in range(N)]; box(m, R, (w/2, -.075, .92), (w, .06, .05), '#9A6838', 0, bev=.012)
    F = shell_in(rm, R, X, Y, h, wall, wins, .24, '#4F8E8A', '#4F8E8A', '#4F8E8A', n=(2, 2), w=.72, hh=.80, pcol='#4F8E8A'); thatch_in(rm, R, X, Y, h, zr, 'y', '#9A7048', P, n=7, straw='#C4B48C')
    m = rm.g['Ceiling']; [pole(m, R, (-X-.05, y, h+.06), (X+.05, y, h+.05), .08, '#9A7048', .10) for y in (.55,)]
    on_wall(rm, F, 'WallBack', p_cobbler_bench(R), 1.24, out=.10); on_wall(rm, F, 'WallBack', p_last_wall(R), 1.24, 1.92, .06, False); rm.put(p_hide_rolls(R), .42, 1.76, 0)
    m = MB(); box(m, R, (0, -.03, 0), (.80, .045, .07), '#8A5E3A', 0, bev=.012); [(rod(m, (x, -.05, 0), (x, -.10, .02), .008), rope(m, (x, -.09, .0), (x, -.09, -.08), ROPE, .008, 4), boot(m, R, x, -.10, -.52*q-.03, q, c, 90, 1.)) for x, q, c in ((-.30, .95, '#5E4436'), (-.10, 1.0, '#4E3A32'), (.10, .92, '#7A5038'), (.30, 1.0, '#5E5648'))]; on_wall(rm, F, 'WallRight', m, 1.45, 1.92, .06, False)
    rm.put(p_tile_like_stove(R), 1.55, 1.50, -40); on_wall(rm, F, 'WallRight', patch_bed(R), 2.58, out=.06); m = MB(); plant(m, R, .0, -.12, 0, .85); on_wall(rm, F, 'WallRight', m, 2.55, 1.02, .06, False)
    on_wall(rm, F, 'WallLeft', p_boot_rack(R), 2.45, out=.06); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 3.25, 1.84, .05, False); rm.put(p_cloth_screen(R), -1.62, -1.50, 62)
    m = p_round_table(R, .40, .56, '#8E5E3A'); z = .56; bowl(m, -.08, .08, z, .12, '#9A6A40'); [soft(m, (-.08+q*math.cos(a), .08+q*math.sin(a), z+.045+zz), (.040, .040, .036), R.choice(('#A82E26', '#B8402E', '#8E241E')), 2, 0, 9, 7) for a, q, zz in [(2.4*i, .022*i**.6, .03*(i < 6)) for i in range(17)]]; clay_mug(m, R, .16, .10, z, '#8A5A34', 20); [tube(m, [(.02+.05*i, -.18, z+.004), (.10+.04*i, -.12, z+.006), (.16+.03*i, -.16, z+.004)], .004, col=c, n=5, reg=PLASTER) for i, c in enumerate(('#A84432', '#D9A848', '#4E8E98'))]; needle(m, R, -.16, -.16, z, 40, .14, '#A89A8A'); rm.put(m, -.50, -.15, solid=.72); rm.put(p_stool(R, .16, .38, '#A87848', '#A84432'), -.72, -.70, 20, solid=.8); rm.put(p_stool(R, .15, .44, '#8E5E3A'), -.62, 1.52, 0)
    b = rm.g['Base']; [hide_scrap(b, R, x, y, s, c, a, z) for x, y, s, c, a, z in ((-1.18, .30, .26, '#B8683A', .4, .004), (-.82, .72, .22, '#A84432', 2, .008), (-1.42, .02, .20, '#5E8A5A', 1.2, .012), (-.42, .86, .24, '#C08A54', 3.1, .005), (-.98, .02, .16, '#4E7E98', 5, .016), (-.12, .62, .15, '#7E9A48', 4, .009), (-1.05, .95, .17, '#D9A848', .9, .013))]; wood_curls(b, R, -.75, .95, .9, .02, 34, ('#B87A46', '#8E5230', '#C9945E'))
    rm.put(p_striped(R, 1.15, .75, ('#8E4A40', '#5E7E92', '#B8885E', '#6E5A78', '#4E6E86')), .62, -.62, 10, .003, solid=False); on_wall(rm, F, 'WallFront', p_trunk(R, .80, .46, .46, '#6E4430', BRASS, BRASS), .72, out=.34); m = MB(); box(m, R, (0, 0, .13), (.34, .28, .26), '#4E6E50', bev=.014); box(m, R, (0, 0, .27), (.36, .30, .045), '#5E7E5E', bev=.012); [book(m, R, 0, 0, .295+.055*i, c, rz=9*i) for i, c in enumerate(('#A84432', '#4E6E92'))]; rm.put(m, .98, -1.66, 14)
    on_wall(rm, F, 'WallFront', p_shelf(R, .85, 2, .22, .32, '#9A6C44', fill_bottles), 3.35, 1.30, .05, False); on_wall(rm, F, 'WallFront', p_basket(R, .20, .24, 'wool'), 2.95, out=.26)
    m = p_hanging_lantern(R, .42); m.hung = True; rm.put(m, -.35, .55, 0, h, 'Ceiling', False)
    rm.light('omni', (1.20, 1.10, .60), '#FF8A3A', 1.6, 3.6, True); rm.light('omni', (-.35, .55, 1.40), '#FFB45E', 2.1, 5.0); rm.light('omni', (-.50, 1.60, 1.15), '#FFB45E', .9, 2.6, True); rm.light('omni', (-1.90, 1.15, 1.62), '#FFB45E', 1.1, 3.2)
    rm.exits += [dict(to='outside', at=[.24, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.24, .05, Y-.62], cam='corner', sky=2.4); return rm
def patch_bed(R):
    """Lettino con coperta di pezze, lungo la parete, testata a sinistra."""
    mb = MB(); w, L = .86, 1.85
    with put(mb, -L/2, -w/2, 0, 90): patchwork_bed(mb, R, w, L, '#A8743E', ('#A84432', '#E6DCC6', '#D9A848', '#5E8A5A', '#B8683A', '#4E7E98', '#8E5A48', '#DCCBA8')); cushion(mb, (0, -.30, .70), .42, '#B8503A', -40, 12, .15)
    return mb
def p_tile_like_stove(R, col='#6E9A5A', H=2.95):
    """Stufa tonda di maiolica verde a bottoni, sportello d'ottone sul fuoco, bollitore."""
    mb = MB(); [tube(mb, [(.24*math.cos(a), .24*math.sin(a), .16), (.33*math.cos(a), .33*math.sin(a), .08), (.31*math.cos(a), .31*math.sin(a), .0)], .035, .028, '#5E564E', 9, PLASTER, 3) for a in (.78, 2.36, 3.93, 5.5)]
    turn(mb, [(0, .13, .6), (.26, .13, .7), (.33, .17, .9), (.34, .22, 1), (.31, .25, .8), (.34, .36, 1), (.355, .55, 1), (.34, .74, 1), (.30, .84, .85), (.33, .87, 1), (.33, .92, 1), (.27, .96, .9), (.20, 1.02, 1), (0, 1.03, 1)], col, reg=PLASTER, n=36, sm=1); [turn(mb, [(q, z-.014, .8), (q+.012, z-.008, 1), (q+.012, z+.008, 1), (q, z+.014, .8)], BRASS, reg=PLASTER, n=36) for q, z in ((.338, .22), (.345, .45), (.350, .65), (.334, .895))]
    for z, q, k in ((.36, .345, 12), (.55, .360, 12), (.74, .345, 12)): [soft(mb, (q*math.cos(a), q*math.sin(a), z-.03), (.06, .06, .06), tuple_hex(col, 1.25), 2, 0, 10, 7) for a in (6.2832*(i+.5*(z == .55))/k for i in range(k)) if not (-2.15 < math.atan2(math.sin(a), math.cos(a)) < -1.0)]
    with put(mb, 0, -.335, .55): turn_y_at(mb, (0, 0, 0), .155, .05, '#A88438'); ring_rod(mb, (0, -.028, 0), .150, .014, BRASS, 26, 'y'); turn_y_at(mb, (0, -.026, 0), .115, .014, '#3A2418'); [rod(mb, (x, -.036, -.10), (x, -.036, .10), .007) for x in (-.06, 0, .06)]
    with put(mb, 0, -.352, .47), glow(mb, '#FF9A3C'): quad(mb, [(-.085, -.006, .02), (.085, -.006, .02), (.085, -.006, .14), (-.085, -.006, .14)], PLASTER, 1.)
    with put(mb, 0, -.34, .29): box(mb, R, (0, 0, 0), (.26, .05, .08), '#5E564E', 0, bev=.012); soft(mb, (0, -.035, -.012), (.03, .03, .03), BRASS, 2, 0, 9, 6)
    tube(mb, [(.10, .08, 1.0), (.10, .08, 1.7), (.10, .08, H)], .062, col='#4A4644', n=16, reg=PLASTER); [turn(mb, [(.064, z, .8), (.074, z+.01, 1), (.074, z+.03, 1), (.064, z+.04, .8)], '#5E5854', (.10, .08, 0), PLASTER, 18) for z in (1.10, 1.62, 2.10)]; kettle(mb, R, -.11, -.06, 1.03); return mb
# ---------- stanza della vedetta
def plaid(a, b, c, k=9): return lambda i, j: c if (i % 3 == 0 and j % 3 == 0) else b if (i % 3 == 0 or j % 3 == 0) else a
def p_bunks(R, L=1.86, w=.80):
    """Letto a castello di assi grezze, coperte scozzesi. Lungo la parete, testata a destra."""
    mb = MB(); c = ('#8E7C68', '#9C8A74', '#7E6E5C'); H = 1.62
    for sx in (-1, 1): [pole(mb, R, (sx*(L/2-.02), y, 0), (sx*(L/2-.02), y, H), .042, '#8E7A62') for y in (-.06, -w+.04)]; [box(mb, R, (sx*(L/2-.02), -w*(i+.5)/4, z), (.035, w/4-.006, hh), R.choice(c), 2) for i in range(4) for z, hh in ((.42, .56), (1.20, .60))]
    for z, seed in ((.34, 1), (1.12, 2)):
        [box(mb, R, (0, y, z), (L-.04, .05, .14), R.choice(c), 0, bev=.012) for y in (-.03, -w+.02)]; soft(mb, (0, -w/2, z-.02), (L-.10, w-.08, .17), '#BDB09A', 5, .05, 24, 10); pat = plaid('#3E4E72', '#B8503A', '#D9A07E'); W, D = w-.06, L*.62; hz = z+.205
        f = lambda u, v: Vector((L/2-.50-D*v, -w/2+(u-.5)*W*1.12, hz+.028*math.sin(v*9+u*4+seed)*math.sin(u*7+seed)-(.20*max(0, (abs(u-.5)-.42)/.08)**1.5 if u < .5 else .03*max(0, (u-.92)/.08))))
        for i in range(12):
            for j in range(18):
                with tint(mb, pat(i, j)): sheet(mb, lambda u, v: f((i+u)/12, (j+v)/18), 2, 2, PLASTER, 1., lambda u, v: (.3+.1*u, .3+.1*v), flip=False)
        with put(mb, L/2-.06, -w/2, 0, -90): cushion(mb, (0, -.24, z+.23), .46, '#CDBFA6', -48, 6*(-1)**seed, .15)
    for z in (.62, .86): pole(mb, R, (-L/2+.05, -w-.0, z), (-L/2+.38, -w-.0, z), .020, '#8E7A62')
    [pole(mb, R, (x, -w-.01, .1), (x, -w-.01, 1.40), .024, '#8E7A62') for x in (-L/2+.38,)]; mb.s = getattr(mb, 's', None) or None; return mb
def tally(mb, R, x, z, rows=5, cols=3, s=.075, col='#4A3A2E'):
    """Giorni di guardia contati a tacche: quattro e una di traverso."""
    for i in range(rows):
        for j in range(cols):
            X, Z = x+j*s*2.1, z-i*s*1.6; [rod(mb, (X+s*.28*k, -.034, Z), (X+s*.28*k+R.uniform(-.006, .006), -.034, Z+s), .0045, col, n=4) for k in range(4)]; rod(mb, (X-s*.12, -.036, Z+s*.2), (X+s*1.0, -.036, Z+s*.8), .0045, col, n=4)
def prop_shutter(mb, R, x, z, w, L=.46, a=62, col=TEALP):
    """Anta a ribalta aperta verso l'interno e retta da una corda."""
    with put(mb, x, -.10, z, 0, -a): [box(mb, R, (0, -.015, -L*(i+.5)/3), (w, .03, L/3-.006), tuple_hex(col, R.uniform(.9, 1.1)), 0, bev=.008) for i in range(3)]; [box(mb, R, (q, -.040, -L/2), (.06, .025, L-.06), tuple_hex(col, .84), 2, bev=.006) for q in (-w*.38, w*.38)]
    for q in (-w*.38, w*.38): p = Vector((x+q, -.10-math.sin(math.radians(a))*L*.95, z-math.cos(math.radians(a))*L*.95)); tube(mb, [p, (x+q, -.06, z+.30)], .009, col=ROPE, n=6, reg=PLASTER, k=1); soft(mb, tuple(p-Vector((0, 0, .02))), (.04, .04, .04), ROPE, 2, .1, 8, 6)
def p_great_lantern(R):
    """La grande lanterna d'ottone della vedetta: piedistallo ottagonale a doghe, vetro verde e ambra, anello."""
    mb = MB(); r = .40; c = '#8E6E50'
    for q, z, hh, col in ((r+.09, .05, .10, '#7E6048'), (r+.05, .62, .09, '#9A7856')): tile(mb, R, ngon(q, 8, .5), col, W_PAINT, z+hh/2, .018, hh, wood=True)
    for i in range(8):
        a = 6.2832*i/8; L = 2*r*math.sin(math.pi/8)
        with put(mb, r*math.cos(math.pi/8)*math.cos(a), r*math.cos(math.pi/8)*math.sin(a), 0, math.degrees(a)+90): [box(mb, R, (-L/2+L*(k+.5)/3, 0, .33), (L/3-.005, .05, .48), tuple_hex(c, R.uniform(.9, 1.1)), 2, bev=.007) for k in range(3)]; box(mb, R, (0, -.024, .20), (L+.02, .03, .04), IRONC, bev=.006); [seg(mb, R, (0, -.02, .40), (0, -.16, .40), (.03, .03), '#7E6048'), rod(mb, (-.06, -.15, .40), (.06, -.15, .40), .016, '#9A7856', reg=W_PAINT[1])] if i in (1, 5) else None
    z = .665; turn(mb, [(0, 0, .6), (.27, 0, .7), (.285, .02, 1), (.27, .045, .9), (.22, .06, 1), (.20, .10, .85), (.245, .115, 1), (.25, .14, 1), (.22, .15, .8), (0, .15, .8)], BRASS, (0, 0, z), PLASTER, 40, 1)
    with glow(mb, '#FFC978'): turn(mb, [(.150, .16, .9), (.165, .25, 1), (.165, .43, 1), (.150, .52, .9)], '#FFC978', (0, 0, z), PLASTER, 30)
    for i in range(8): a = 6.2832*(i+.5)/8; p = lambda q, h: (q*math.cos(a), q*math.sin(a), z+h); tube(mb, [p(.205, .15), p(.235, .24), p(.235, .44), p(.205, .54)], .013, col=BRASS, n=8, reg=PLASTER, k=4); soft(mb, p(.236, .325), (.036, .036, .036), BRASS, 2, 0, 9, 7)
    for i in range(8):                                                                              # vetri colorati fra i montanti
        a = 6.2832*i/8; w = .070
        with put(mb, 0, 0, z, math.degrees(a)+90), glow(mb, '#8FC27A' if i % 2 else '#FFB860'): both(mb, [(-w, -.196, .19), (w, -.196, .19), (w, -.196, .24), (-w, -.196, .24)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [.8]*4); both(mb, [(-w, -.196, .45), (w, -.196, .45), (w, -.196, .50), (-w, -.196, .50)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [.8]*4)
    for h_ in (.255, .435): ring_rod(mb, (0, 0, z+h_), .215, .009, BRASS, 40)
    turn(mb, [(0, .53, .5), (.24, .53, .7), (.265, .55, 1), (.25, .575, .9), (.17, .63, 1), (.12, .66, .8), (.135, .68, 1), (.13, .72, 1), (.07, .77, .9), (.045, .79, .8), (.055, .82, 1), (.03, .85, .9), (0, .855, 1)], BRASS, (0, 0, z), PLASTER, 40, 1); [soft(mb, (.128*math.cos(a), .128*math.sin(a), z+.690), (.022, .022, .022), '#5E4420', 2, 0, 7, 5) for a in (6.2832*i/10 for i in range(10))]; ring_rod(mb, (0, 0, z+.925), .062, .012, BRASS, 24, 'y'); return mb
def p_marsh_map(R):
    """Tavolo ottagonale basso con la carta della palude, rotoli, sassi e bussola."""
    mb = MB(); B = [(x*.66, y*.42) for x, y in ngon(1.06, 8, .5)]; h = .62; y = -.46
    for i in range(5): tile(mb, R, clip(rect_poly(-.8, .8, y, y+.184), B), R.choice(('#9A7452', '#8A6646', '#A88260')), W_PAINT, h, .012, .055, .004, wood=True) if clip(rect_poly(-.8, .8, y, y+.184), B) else None; y += .184
    [seg(mb, R, (sx*.40, sy*.22, h-.03), (sx*.50, sy*.30, 0), (.07, .07), '#7E5E44') for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, 0, .22), (.90, .05, .06), '#7E5E44', 0); z = h+.034
    C1, C2, C3 = hx('#E0C48C'), hx('#5E9A94'), hx('#C49A5E')
    def cc(u, v): q = n3((u*2.6+3, v*2., 5), 1.4)+.5*n3((u*6, v*5, 1), 1.); e = min(u, 1-u, v, 1-v); k = .82+.18*min(1, e*9); return tuple(t*k for t in (C2 if abs(q) < .085 or q < -.42 else C3 if abs(q) < .125 else C1))
    f = lambda u, v: Vector((.80*(u-.5)+.012*math.sin(v*17), .50*(v-.5)+.010*math.sin(u*19), z+.006+.030*max(0, abs(u-.5)-.42)/.08*(1+math.sin(v*5))*.5)); sheet(mb, f, 70, 46, PLASTER, cc, lambda u, v: (.2+.5*u, .2+.5*v), smooth=False)
    P = [(-.30, -.12), (-.18, -.04), (-.06, -.09), (.08, .02), (.20, .00), (.29, .12)]; [rod(mb, (*lerp2(a, b, q), z+.010), (*lerp2(a, b, q+.28), z+.010), .004, '#A8362A', n=4) for a, b in zip(P, P[1:]) for q in (.05, .55)]; [rod(mb, (.29+s_*.022, .10, z+.011), (.29-s_*.022, .14, z+.011), .005, '#A8362A', n=4) for s_ in (-1, 1)]
    [soft(mb, (x, y_, z), (.075, .060, .042), c, 2.3, .08, 12, 8, S_PAINT[0]) for x, y_, c in ((-.36, .19, '#8E98A0'), (.37, .20, '#A39C90'), (.36, -.20, '#7E8890'), (-.35, -.21, '#9A9084'))]; [scroll(mb, R, (x, y_, z+.03), .34, .026) for x, y_ in ((.56, -.02), (.50, .03), (-.55, -.05))]
    turn(mb, [(0, 0, .7), (.050, 0, .8), (.054, .018, 1), (.046, .020, .9)], BRASS, (.12, .30, z), PLASTER, 22); turn(mb, [(.046, .0195, 1), (0, .0195, 1)], '#EDE2C6', (.12, .30, z), PLASTER, 18); rod(mb, (.09, .29, z+.022), (.15, .31, z+.022), .0035, '#A8362A', n=4); clay_mug(mb, R, -.44, .10, z, '#7E5A40', 200); return mb
def lerp2(a, b, t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
def p_rope_hatch(R):
    """Botola aperta con la carrucola: la cesta sale e scende con la corda."""
    mb = MB(); merge(mb, p_open_hatch(R, .78, .78, '#8E7258')); reed_basket(mb, R, 'bowl', 0, -.02, .10, 1.15); ring_rod(mb, (0, -.02, .42), .040, .010, IRONC, 18, 'y'); [tube(mb, [(.17*math.cos(a), -.02+.17*math.sin(a), .24), (0, -.02, .42)], .010, col=ROPE, n=6, reg=PLASTER, k=1) for a in (.5, 2.1, 3.7, 5.3)]; rope(mb, (0, -.02, .46), (0, -.02, 1.36), ROPE, .013, 26)
    soft(mb, (0, -.02, 1.34), (.17, .08, .24), '#8E6A48', 2.4, .02, 16, 12, W_PAINT[1]); turn_y_at(mb, (0, -.065, 1.46), .045, .02, IRONC); rope(mb, (0, -.02, 1.56), (0, -.02, 2.75), ROPE, .013, 26); rope(mb, (.075, -.02, 1.46), (.36, -.02, .10), ROPE, .011, 26); return mb
def p_ox_horn(R):
    """Corno di segnalazione appeso a due corde, fasce d'ottone."""
    mb = MB(); P = [Vector((.42*math.cos(a), 0, -.62+.34*math.sin(a))) for a in (math.radians(lerp(-172, -18, i/14)) for i in range(15))]
    for i, (a, b) in enumerate(zip(P, P[1:])): q = (i+.0)/13; tube(mb, [a, b], lerp(.018, .078, i/14), lerp(.018, .078, (i+1)/14), ('#3E302A', '#5E4838', '#8A6E52', '#A88C68')[min(3, int(q*4))], 16, PLASTER, 1, caps=i in (0, 13))
    for i in (1, 6, 12): d = (P[i+1]-P[i-1]).normalized(); tube(mb, [P[i]-d*.022, P[i]+d*.022], lerp(.018, .078, i/14)+.007, col=BRASS, n=18, reg=PLASTER, k=1)
    e = P[-1]; d = (P[-1]-P[-2]).normalized(); tube(mb, [e, e+d*.004], .064, col='#241A16', n=18, reg=PLASTER, k=1); [rope(mb, tuple(P[i]+Vector((0, 0, .03))), (.0+.06*(i-6)/6, 0, 0), ROPE, .010, 20) for i in (2, 11)]; mb.hung = True; return mb
def p_shell_mobile(R):
    mb = MB(); rod(mb, (0, 0, 0), (0, 0, -.22), .006, ROPE, reg=PLASTER); ring_rod(mb, (0, 0, -.30), .13, .010, '#A88A62', 26); [tube(mb, [(0, 0, -.20), (.13*math.cos(a), .13*math.sin(a), -.30)], .004, col=ROPE, n=4, reg=PLASTER, k=1) for a in (0, 2.09, 4.19)]
    for i in range(9):
        a = 6.2832*i/9; q = .13 if i % 3 else .06; x, y, L = q*math.cos(a), q*math.sin(a), R.uniform(.28, .52); rod(mb, (x, y, -.30), (x, y, -.30-L), .0028, '#D9CDB0', n=4)
        for k in range(4): s = R.uniform(.045, .070); soft(mb, (x, y, -.30-L*(k+1)/4-s/2), (s, s*.45, s*.85), R.choice(('#EADCC6', '#D9B8A4', '#C99A86', '#F0E8D8', '#B8A08A')), 2.2, .08, 12, 8)
    mb.hung = True; return mb
def p_flag_line(R, L=1.7):
    """Fila di bandierine da segnalazione su una corda, coi pali sotto."""
    mb = MB(); f = lambda t: Vector((L*(t-.5), -.06, -.14*math.sin(math.pi*t))); tube(mb, [f(i/16) for i in range(17)], .009, col=ROPE, n=6, reg=PLASTER, k=1)
    for i, c in enumerate(('#B8362E', '#E2A83A', '#EDE6D6', '#4E9A92', '#3E5E92', '#D9703A')):
        p = f((i+.55)/6.2); w, hh = L/6.2*.80, .30; g = lambda u, v: p+Vector((w*(u-.5), -.018*math.sin(u*6+i)*(.3+v), -hh*v+.02*math.sin(u*5+i)*v)); 
        with tint(mb, c): both_sheet(mb, g, 8, 8)
    return mb
def marsh_watch_room(R):
    rm = Room('marsh_watch_room'); r, h = 2.36, 2.3; C = r/math.cos(math.pi/8); B = ngon(C, 8, .5); b = rm.g['Base']; fl_planks(b, R, B, .20, ('#9A8A76', '#A89884', '#8A7A68', '#B0A08C')*4+('#C0623E', '#7E8E92')); rim(rm, R, B, '#7E6E5A'); poly_box(rm, B, h); L = 2*r*math.tan(math.pi/8)
    for i in range(8): a = 6.2832*(i+.5)/8; pole(b, R, (C*1.05*math.cos(a), C*1.05*math.sin(a), -.62), (C*1.05*math.cos(a), C*1.05*math.sin(a), -.02), .11, '#75644F')
    for i in range(8):
        d = 45*i; m = rm.g[side(d)]
        with on_in(m, r, d), put(m, -L/2):
            n = 10; [box(m, R, (L*(k+.5)/n, -.02, h/2), (L/n-.004, .035, h), R.choice(('#A09280', '#8E8070', '#B0A290', '#968876', '#A09280', '#857766', '#C4683E' if k in (0, 9, 4) else '#9A8C7A')), 2, bev=.006) for k in range(n)]
            with tint(m, '#3A322C'): quad(m, [(0, .004, 0), (L, .004, 0), (L, .004, h), (0, .004, h)], PLASTER, .6)
            box(m, R, (L/2, -.05, .07), (L, .05, .14), '#7E6E5A', 0, bev=.012); pole(m, R, (0, -.06, h-.05), (L, -.06, h-.05), .075, DRIFT, .08)
            if d in (45, 90, 135, 225, 315): w = 1.16 if d < 180 else .72; window_in(m, R, L/2, .98, w, .72, '#9A8A74', muntins=(0, 0)); prop_shutter(m, R, L/2, .98+.80, w+.06, .44 if d < 180 else .34)
            if d == 0: door_in(m, R, L/2, 1.0, 1.98, '#B8503A', False, DRIFT)
            if d == 135: tally(m, R, .08, 1.62, 6, 1, .07)
            if d == 90: tally(m, R, .06, 1.72, 7, 1, .07); tally(m, R, L-.24, 1.72, 7, 1, .07)
    for i in range(8): a = 45*(i+.5); m = rm.g[side(a)]; x, y = (C-.05)*math.cos(math.radians(a)), (C-.05)*math.sin(math.radians(a)); pole(m, R, (x, y, -.02), (x, y, h+.12), .095, DRIFT); lash(m, (x, y, h-.18), .11, k=4); lash(m, (x, y, .18), .11, k=3); [seg(m, R, (x*.985, y*.985, h-.52), (x*.80+s_*.30*math.sin(math.radians(a)), y*.80-s_*.30*math.cos(math.radians(a)), h+.02), (.06, .06), DRIFT) for s_ in (0,)]
    cone_roof(rm, R, r+.12, h, 1.85, '#C4B48C', '#9A8468', 8); m = rm.g['Ceiling']; q, z = 1.02, h+1.02
    P = [Vector((q*math.cos(6.2832*(i+.5)/8), q*math.sin(6.2832*(i+.5)/8), z)) for i in range(8)]; [pole(m, R, P[i], P[(i+1) % 8], .055, '#A08A6C', .06) for i in range(8)]; [lash(m, p, .085, (0, 0, 1), 4) for p in P]; [pole(m, R, p, (0, 0, z), .035, '#A08A6C') for p in P[::1]]; turn(m, [(0, z-.06, .8), (.13, z-.06, .9), (.13, z+.06, 1), (0, z+.06, 1)], '#8A7050', reg=W_PAINT[1], n=18); rope(m, (0, 0, z), (0, 0, h+1.8), ROPE, .018, 14)
    def at(g_deg, piece, t=0., z=0., out=0., solid=True): a = math.radians(g_deg); q = r-.05-out; rm.put(piece, q*math.cos(a)-t*math.sin(a)*-1*-1, q*math.sin(a)+t*math.cos(a), g_deg-90, z, side(g_deg) if z > .3 else 'Base', solid)
    rm.put(p_great_lantern(R), 0, .10, solid=.74); rm.put(p_curved_bench(R, 2.22, 44, 134, '#C0522E', ('#3E4E78', '#C0522E', '#8E9A7A', '#C9683E')), 0, 0, solid=False); [rm.col.append((Matrix.Rotation(math.radians(a), 4, 'Z'), [1.76, -.34, 0], [2.3, .34, .9])) for a in (52, 71, 90, 109, 127)]
    m = MB(); weave(m, R, .46, .95, flat(0, 0, .66), '#B8482E', slab(-.6, .6, -.26, .9, -.2, .61), None, 24, 42, stripes('#B8482E', '#D9804E', 7, .2, 1), stiff=1.); rm.put(m, 1.86*math.cos(2.18), 1.86*math.sin(2.18), 125-90, -.13, 'Base', False)
    at(180, p_bunks(R), 0, 0, .02); m = p_round_stove_small(R); rm.put(m, -1.42, -1.42, -45); rm.put(p_marsh_map(R), -.34, -1.40, 6, solid=.86); rm.put(p_stool(R, .17, .50, '#A87C54'), -1.12, -1.02, 20); rm.put(p_rope_hatch(R), 1.12, -1.40, 0, solid=.86); rm.put(p_spyglass(R), 1.42, .98, -48, solid=.55)
    [rm.put(jar_group(R, k), x, y) for x, y, k in ((-1.95, -1.05, 5), (-.98, 1.36, 3))]
    o = p_ox_horn(R); rm.put(o, .62, .95, 20, h+.42, 'Ceiling', False); rm.put(p_shell_mobile(R), -1.20, -1.62, 0, h+.12, 'Ceiling', False); at(22, p_flag_line(R, 1.5), 0, 1.98, .22, False); at(338, p_cloaks(R, .7), .0, 1.70, .10, False); at(270, p_store_shelf(R), 0, 1.55, .02, False); at(270, p_tool_rail(R, ('blade', 'mallet', 'saw'), .8, .30), 0, 1.35, .02, False)
    rm.put(p_flag_basket(R), 1.72, -.62) if False else None; m = p_hanging_lantern(R, .55); m.hung = True; rm.put(m, 1.38, -1.12, 0, h+.10, 'Ceiling', False); at(200, p_wall_lantern(R), 0, 1.92, .10, False)
    [tube(b, [(cx+r_*(1-.04*i/8)*math.cos(i*.7), cy+r_*(1-.04*i/8)*math.sin(i*.7), .015+.004*(i // 9)) for i in range(27)], .011, col=ROPE, n=6, reg=PLASTER, k=1) for cx, cy, r_ in ((.95, .85, .13), (.42, -1.72, .12))]; tube(b, [(-.75, -.45, .012), (-.4, -.62, .012), (.05, -.55, .012), (.35, -.72, .012), (.62, -.95, .012)], .011, col=ROPE, n=6, reg=PLASTER, k=5)
    rm.light('omni', (0, .10, 1.02), '#FFB45E', 3.2, 6.2, True); rm.light('omni', (-1.28, -1.28, .45), '#FF8A3A', 1.0, 2.6, True); rm.light('omni', (1.38, -1.02, 1.50), '#FFB45E', 1.0, 3.2); rm.light('omni', (-1.95, -.72, 1.70), '#FFB45E', .8, 2.6)
    rm.exits += [dict(to='outside', at=[r-.12, 0, 0])]; rm.info = dict(size=[2*r, 2*r, 4.2], spawn=[r-.62, .05, 0], cam='corner', sky=2.8); return rm
def jar_group(R, k=5):
    mb = MB()
    for i in range(k): a = 2.4*i; q = .085*i**.5*1.15; jar(mb, q*math.cos(a), q*math.sin(a), 0, R.choice(('#8A4A34', '#5E8E92', '#7E5238', '#A8623E', '#6E8A7A')), R.uniform(.15, .22), .062); soft(mb, (q*math.cos(a), q*math.sin(a), .16), (.10, .10, .035), R.choice(('#C9A878', '#8A5E3A')), 2.6, .05, 10, 6) if False else None
    return mb
def p_store_shelf(R): return p_shelf(R, 1.0, 1, .22, .3, '#8E7A62', fill_bottles)
def p_round_stove_small(R, H=3.3):
    """Stufetta di ghisa a colonna, col bollitore."""
    mb = MB(); [tube(mb, [(.15*math.cos(a), .15*math.sin(a), .16), (.24*math.cos(a), .24*math.sin(a), .07), (.22*math.cos(a), .22*math.sin(a), 0)], .025, .018, '#4A4240', 8, PLASTER, 3) for a in (.78, 2.36, 3.93, 5.5)]; turn(mb, [(0, .12, .6), (.17, .12, .8), (.22, .16, 1), (.20, .19, .8), (.23, .30, 1), (.24, .42, 1), (.20, .56, 1), (.18, .59, .8), (.25, .61, 1), (.25, .635, 1), (.18, .645, .9), (0, .65, .9)], '#5E524C', reg=PLASTER, n=30, sm=1); [ring_rod(mb, (0, 0, z), q, .008, '#7A6A5E', 30) for z, q in ((.30, .232), (.47, .228))]
    with put(mb, 0, -.235, .37): turn_y_at(mb, (0, 0, 0), .095, .03, '#4A4240'); ring_rod(mb, (0, -.018, 0), .092, .009, BRASS, 22, 'y')
    with put(mb, 0, -.253, .37), glow(mb, '#FF9A3C'): quad(mb, [(-.045, -.006, -.05), (.045, -.006, -.05), (.045, -.006, .05), (-.045, -.006, .05)], PLASTER, 1.)
    [rod(mb, (x, -.262, .315), (x, -.262, .425), .005) for x in (-.03, 0, .03)]; tube(mb, [(.07, .08, .63), (.07, .08, 1.7), (.07, .08, H)], .050, col='#4A4240', n=14, reg=PLASTER); kettle(mb, R, -.08, -.04, .65); return mb
# ---------- affumicatoio
def gold_fish(mb, R, x, z, l=.30, y=0., col=None, rz=0.):
    """Pesce appeso per la coda, corpo pieno, pinne, occhio e branchia: argento oppure dorato dal fumo."""
    c = col or R.choice(('#D9962E', '#C9822A', '#E2AC44', '#B87426'))
    with put(mb, x, y, z, rz, 0, R.uniform(-3, 3)):
        soft(mb, (0, 0, -l), (l*.27, l*.15, l*.86), c, 2.1, .02, 14, 13); soft(mb, (0, -.002, -l*.96), (l*.20, l*.155, l*.70), tuple_hex(c, 1.32), 2.1, .02, 12, 10) if False else None
        both(mb, [(0, 0, -l*.20), (l*.15, 0, .02), (0, 0, -l*.05), (-l*.15, 0, .02)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [tuple(q*.8 for q in hx(c))]*4); [both(mb, [(sg*l*.11, 0, -l*.42), (sg*l*.23, 0, -l*.50), (sg*l*.12, 0, -l*.64)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(q*.72 for q in hx(c))]*3) for sg in (-1, 1)]
        soft(mb, (l*.03, -l*.072, -l*.905), (.014, .008, .014), '#F0E6CC', 2, 0, 7, 5); soft(mb, (l*.03, -l*.080, -l*.90), (.007, .006, .007), '#201812', 2, 0, 6, 4); tube(mb, [(-l*.09, -l*.055, -l*.78), (0, -l*.082, -l*.75), (l*.09, -l*.055, -l*.79)], .003, col=tuple_hex(c, .6), n=4, reg=PLASTER, k=2); rod(mb, (0, 0, -.01), (0, 0, .05), .004, ROPE, n=4)
def fish_rail(mb, R, p, q, k, cols, l=.36):
    p, q = Vector(p), Vector(q); a = math.degrees(math.atan2(q.y-p.y, q.x-p.x)); pole(mb, R, p, q, .036, '#7E5A3E')
    for i in range(k): t = p.lerp(q, (i+.5)/k); gold_fish(mb, R, t.x, t.z-.06, l*R.uniform(.88, 1.10), t.y, R.choice(cols), a+R.gauss(0, 10)); lash(mb, t, .040, (q-p), 2, .007)
SILVER = ('#8FA4B4', '#7E96A8', '#A2B2BA', '#6E8898', '#9AA8A4'); GOLDF = ('#D9962E', '#C9822A', '#E2AC44', '#B87426', '#D0A050')
def p_smoke_kiln(R, w=1.9, H=2.95):
    """Forno d'affumicatura: bocca ad arco con le ante aperte, due file di pesci dorati sul fuoco, cappa a gradoni e canna."""
    mb = MB(); d = .82; K = ('#8E4E3A', '#9C5A42', '#7E4434', '#A8664C', '#8A5444'); W, Hh = 1.06, 1.42; z0 = .32; hole = lambda u, v: in_arch(u, v-z0, W, Hh, 1., .02) if v > z0 else False
    for f, U, sk in ((lambda u, v: Vector((u, -d, v)), (-w/2, w/2), hole), (lambda u, v: Vector((w/2, u-d, v)), (0, d), None), (lambda u, v: Vector((-w/2, -u, v)), (0, d), None)): brick_skin(mb, R, f, U, (0, 1.98), .24, .095, K, .035, .008, S_PAINT[0], sk, '#4A3A34')
    for i, (q, z) in enumerate(((1.0, 1.98), (.86, 2.20), (.70, 2.42), (.54, 2.64))):
        ww, dd = w*q, d*(q*.9+.1); stone_box(mb, R, (0, -dd/2, z+.04), (ww+.10, dd+.05, .085), '#8A7A70' if i == 0 else '#7E5A4C', .02); zz = z+.08
        for f, U in ((lambda u, v: Vector((u, -dd, v)), (-ww/2, ww/2)), (lambda u, v: Vector((ww/2, u-dd, v)), (0, dd)), (lambda u, v: Vector((-ww/2, -u, v)), (0, dd))): brick_skin(mb, R, f, U, (zz, zz+(.14 if i < 3 else H-zz)), .22, .075, K, .03, .008, S_PAINT[0], None, '#4A3A34')
    with put(mb, 0, -d, z0): recess(mb, R, W, Hh, .62, 1., 0., '#5E3A2C', .42, ('#8A7E76', '#7A6E68', '#9A8E84', '#6E645E'), .17, .5, -.05)
    box(mb, R, (0, -d-.07, z0-.04), (W+.34, .24, .10), '#7E726A', bev=.025)
    with put(mb, 0, -d+.30, z0+.03): embers(mb, R, W*.86, .46, 46, .07, .9); [log(mb, R, (-.34+.13*k, -.10*(-1)**k, .05), (.05+.12*k, .12*(-1)**k, .09), .045, wob=.12, seg=1) for k in range(4)]
    with put(mb, 0, -d+.32, z0+.10): flame(mb, R, .34, .52, 7)
    for z, k in ((z0+.88, 8), (z0+1.24, 6)):
        ww = W*.90 if z < z0+1. else W*.66; rod(mb, (-ww/2, -d+.20, z), (ww/2, -d+.20, z), .014, IRONC); [gold_fish(mb, R, -ww/2+ww*(i+.5)/k, z-.02, .27, -d+.20, R.choice(GOLDF)) for i in range(k)]
    for sx in (-1, 1):                                                                              # ante di legno ferrate, spalancate
        with put(mb, sx*(W/2+.10), -d-.05, z0-.02, 62 if sx < 0 else 180-62):
            ww = W/2+.02; n = 4
            for i in range(n):
                x = -ww+ww*(i+.5)/n; q = -x/ww if True else 0; t = 1-q; hh = Hh-(W/2)*(1-math.sqrt(max(0, 1-(t)**2)))+.02 if True else Hh; [box(mb, R, (x, y_, hh/2), (ww/n-.005, .040, hh), R.choice(('#8A5A3A', '#9A6844', '#7E5032')), 2, bev=.008) for y_ in (0,)]
            [box(mb, R, (-ww/2, y_, z), (ww-.02, .020, .055), IRONC, 0, bev=.005) for z in (.26, .86) for y_ in (-.028, .028)]; ring_rod(mb, (-ww+.08, -.05, .56), .05, .008, IRONC, 18, 'y')
    return mb
def p_gut_table(R, L=1.65, w=.66, h=.80):
    """Tavolo di pietra per pulire il pesce: vasca, cassetta del sale, coltelli, squame."""
    mb = MB(); stone_box(mb, R, (0, 0, h-.06), (L, w, .15), '#A39A90', .035); [stone_box(mb, R, (sx*(L/2-.24), 0, (h-.13)/2), (.26, w-.12, h-.13), '#8E857C', .04) for sx in (-1, 1)]; z = h+.016
    with put(mb, -L*.24, .04, z, 5): [box(mb, R, (x, y, .06), s, '#8A5E3C', o, bev=.010) for x, y, s, o in ((0, -.15, (.46, .03, .12), 0), (0, .15, (.46, .03, .12), 0), (-.23, 0, (.03, .32, .12), 1), (.23, 0, (.03, .32, .12), 1))]; soft(mb, (0, 0, .015), (.42, .27, .10), '#EFE9E2', 3, .14, 26, 12); [soft(mb, (R.gauss(0, .11), R.gauss(0, .06), .095), (.020, .018, .014), '#FBF8F2', 2, .2, 6, 4) for _ in range(46)]
    [knife(mb, R, L*.22+.085*i, -.08, z, 82+4*i) for i in range(4)]; bowl(mb, .06, .18, z, .085, '#8A5E3C'); [soft(mb, (R.uniform(-.1, .5), R.uniform(-.26, .20), z), (.018, .014, .007), R.choice(('#D9DEDC', '#B8C4C8', '#EFE9E2')), 2, .2, 5, 4) for _ in range(60)]
    for x, y, a in ((.10, -.20, 75), (.30, .20, 100)):
        with put(mb, x, y, z+.030, a, 90): gold_fish(mb, R, 0, .16, .32, 0, '#8FA4B4')
    return mb
def p_fish_basket(R, s=1., k=18):
    mb = MB(); reed_basket(mb, R, 'bowl', 0, 0, 0, 2.0*s); 
    for i in range(k):
        a = 2.4*i; q = .15*s*(i/k)**.5
        with put(mb, q*math.cos(a), q*math.sin(a), .17*s+.05*s*(1-i/k)+.03, math.degrees(a)+R.uniform(-30, 30), R.uniform(20, 62)): gold_fish(mb, R, 0, .17, .30*s, 0, R.choice(SILVER))
    return mb
def p_hung_scale(R):
    """Bilancia da peso appesa alla trave: giogo di ferro, catene, piatto d'ottone coi pesi."""
    mb = MB(); chain(mb, [(0, 0, 0), (0, 0, -.55)], .055); ring_rod(mb, (0, 0, -.58), .050, .013, IRONC, 20, 'y'); curve_seg(mb, R, (-.48, 0, -.80), (0, 0, -.58), (.48, 0, -.72), (.045, .035), BRASS, 10); soft(mb, (0, 0, -.72), (.09, .06, .14), BRASS, 2.6, 0, 12, 9); z = -1.55
    for a in (.5, 2.6, 4.7): chain(mb, [(-.46, 0, -.82), (-.46+.27*math.cos(a), .27*math.sin(a), z+.03)], .030)
    turn(mb, [(0, z-.045, .7), (.16, z-.035, .8), (.29, z+.01, 1), (.305, z+.025, 1.1), (.285, z+.018, .8), (.15, z-.018, .6), (0, z-.026, .55)], BRASS, (-.46, 0, 0), PLASTER, 36, 1)
    for x, y, s in ((-.56, .04, 1.2), (-.43, -.06, 1.), (-.38, .08, .8), (-.50, -.13, .7)): turn(mb, [(0, 0, .7), (.045*s, 0, .8), (.047*s, .07*s, 1), (.020*s, .085*s, .8), (.022*s, .10*s, 1), (0, .11*s, 1)], '#5E5E66', (x, y, z-.022), PLASTER, 16)
    chain(mb, [(.46, 0, -.74), (.46, 0, -1.05)], .035); turn(mb, [(0, -1.24, .6), (.07, -1.23, .8), (.085, -1.12, 1), (.05, -1.06, .9), (0, -1.05, .9)], '#5E5E66', (.46, 0, 0), PLASTER, 18); mb.hung = True; return mb
def marsh_smoke_hall(R):
    rm = Room('marsh_smoke_hall'); X, Y, h = 3.2, 2.4, 3.0; K = ('#8E5A46', '#9C6850', '#7E4E3E', '#A87258', '#8A6254', '#96604A'); D_ = '#6E5440'; marsh_deck(rm, R, X, Y, ('#94714F', '#A07C58', '#846244', '#AC8862'), ('#6E7E56', '#7E8A60'), .24, '#6E5440'); wins = (('WallLeft', 1.05, 1.25), ('WallFront', 1.25, 1.2))
    def wall(m, w, g): brick_skin(m, R, lambda u, v: Vector((u, -.012, v)), (0, w), (0, 1.94), .25, .098, K, .032, .008, S_PAINT[0], None, '#5A463C'); [box(m, R, (w*(i+.5)/round(w/.2), -.015, 2.50), (w/round(w/.2)-.005, .035, 1.06), R.choice(('#7E604A', '#8A6A52', '#725642', '#94735A')), 2, bev=.007) for i in range(round(w/.2))]; box(m, R, (w/2, -.05, 1.98), (w, .10, .13), D_, 0, bev=.02)
    F = shell_in(rm, R, X, Y, h, wall, wins, -.81, '#B83A2A', D_, '#B8503A', n=(3, 3), w=.70, hh=.62, pcol=D_); reed_ceiling(rm, R, X, Y, h, 6, D_, ('#6E5440', '#7A5E48', '#624A38'))
    m = rm.g['Ceiling']; pole(m, R, (-X-.05, .55, h-.16), (X+.05, .55, h-.16), .13, '#7E6048', .08)
    on_wall(rm, F, 'WallBack', p_smoke_kiln(R), 3.05, out=.03)
    for i, y in enumerate((-1.62, -1.02, -.42, .18, .78, 1.38)):
        mb = MB(); fish_rail(mb, R, (-X+.05, y, 0), (-1.12, y+R.uniform(-.05, .05), 0), 10, SILVER+GOLDF[:2] if i < 3 else GOLDF+SILVER[:1], .56); rm.put(mb, 0, 0, 0, 2.42, 'WallLeft', False)
    [pole(rm.g['WallLeft'], R, (x, -Y+.05, 2.48), (x, Y-.05, 2.48), .052, D_) for x in (-X+.22, -1.25)]; [pole(rm.g['WallLeft'], R, (-1.25, y, 2.48), (-1.25, y, h-.05), .045, D_) for y in (-1.3, .3, 1.7)]
    rm.put(p_gut_table(R), -2.22, -.98, 4); rm.put(p_fish_basket(R, 1.15, 24), -2.42, 1.02); rm.put(p_fish_basket(R, 1.25, 28), -1.55, -1.92) if False else rm.put(p_fish_basket(R, 1.2, 26), -2.72, -1.95); rm.put(p_barrel(R, .23, .5), -2.80, .25); rm.put(p_bucket(R, .15, .25, '#A8B4B8'), -1.98, .05); rm.put(p_crate(R, .5, .30), -1.98, -1.92, 12)
    rm.put(p_hung_scale(R), 1.35, .55, 0, h-.28, 'Ceiling', False); on_wall(rm, F, 'WallBack', p_logs(R, 1.15, 5), 5.05, out=.0); rm.put(p_chop_block(R), 1.55, 1.12, 20); [rm.put(p_barrel(R, q, z), x, y, 30*i) for i, (x, y, q, z) in enumerate(((2.82, 1.25, .30, .72), (2.84, .58, .27, .66), (2.30, .92, .25, .60)))]; m = p_barrel(R, .22, .48); rm.put(m, 2.84, .92, 0, .70, 'WallRight', False)
    rm.put(p_handcart(R), 1.62, -1.45, 160); rm.put(p_traps(R), 2.62, -1.95, 40); rm.put(p_salt_trough(R), 2.72, -.45, 90)
    on_wall(rm, F, 'WallRight', p_tool_rail(R, ('blade', 'saw', 'blade', 'mallet', 'blade'), 1.2, .36), 2.55, 1.60, .06, False); on_wall(rm, F, 'WallRight', p_lure_board(R), 4.05, 1.55, .06, False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 4.40, 1.88, .06, False); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 2.95, 1.86, .06, False); on_wall(rm, F, 'WallFront', p_tally_board(R), 5.2, 1.55, .06, False)
    [on_wall(rm, F, g, p_hanging_food(R, .6, ('garlic', 'herb', 'onion')), t, 1.90, .06, False) for g, t in (('WallRight', .85), ('WallBack', 1.02))]; m = MB(); candlestick(m, R, 0, 0, 0, .10); merge(m, _tinbox(R), .22, .04, 0); rm.put(m, .72, -1.98, 0, 0, 'Base', False)
    b = rm.g['Base']; [soft(b, (R.gauss(-1.5, .35), R.gauss(-.7, .5), .002), (.022, .018, .006), R.choice(('#D9DEDC', '#B8C4C8', '#EFE9E2')), 2, .2, 5, 4) for _ in range(90)]
    for x, y, a in ((-1.32, -1.35, 30), (-1.18, .12, 120), (-.70, 1.12, 80)):
        with put(b, x, y, .030, a, 90): gold_fish(b, R, 0, .15, .30, 0, R.choice(SILVER))
    [tube(b, [(cx+r_*(1-.04*i/8)*math.cos(i*.7), cy+r_*(1-.04*i/8)*math.sin(i*.7), .015+.004*(i // 9)) for i in range(27)], .012, col=ROPE, n=6, reg=PLASTER, k=1) for cx, cy, r_ in ((.55, 1.25, .13), (-1.12, -1.95, .14))]
    rm.light('omni', (-.15, 1.18, .85), '#FF8A3A', 3.2, 6.2, True); rm.light('omni', (1.20, 1.98, 1.60), '#FFB45E', 1.3, 3.8); rm.light('omni', (.25, -1.98, 1.58), '#FFB45E', 1.3, 3.8); rm.light('omni', (-1.0, -.3, 1.75), '#FFAA5A', 1.5, 4.4); rm.light('omni', (.72, -1.85, .40), '#FFB45E', .5, 2.0, True); rm.light('omni', (2.2, -.6, 1.75), '#FFB45E', .8, 3.6)
    rm.exits += [dict(to='outside', at=[-.81, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, h], spawn=[-.81, .05, Y-.62], cam='corner', sky=2.2); return rm
# ---------- casa tonda sopra l'affumicatoio
SEAT = '#4E9A92'
def flat_poly(mb, P, col, y=0., q=1.):
    with tint(mb, col): mb.add([(a, y, b) for a, b in P], [tuple(range(len(P)))], [uv(PLASTER, .35+.05*(i % 3), .4) for i in range(len(P))], [q]*len(P), smooth=False)
def fish_painted(mb, x, z, L=.36, sg=1, col='#C9683E', y=-.052):
    """Pesce dipinto a pennello sul fregio, con squame e pinne chiare."""
    n = 12; T = [i/n for i in range(n+1)]; e = lambda t: .15*L*math.sin(math.pi*min(1, t*.92+.02))**.8; up = [(x+sg*L*(t-.5)*.8, z+e(t)) for t in T]; dn = [(x+sg*L*(t-.5)*.8, z-e(t)) for t in T[::-1]]
    for k in range(n): Q = [up[k], up[k+1], (up[k+1][0], 2*z-up[k+1][1]), (up[k][0], 2*z-up[k][1])]; flat_poly(mb, Q[::-1] if sg > 0 else Q, col, y, R_(k))
    xt = x+sg*L*.36; [flat_poly(mb, Q if sg > 0 else Q[::-1], tuple_hex(col, .85), y) for Q in ([(xt, z), (xt+sg*L*.20, z-.02*L), (xt+sg*L*.24, z+.20*L)][::1], [(xt, z), (xt+sg*L*.24, z-.20*L), (xt+sg*L*.20, z+.02*L)])]
    [tube(mb, [(x+sg*L*(q-.02), y-.002, z+.09*L), (x+sg*L*(q-.06), y-.002, z), (x+sg*L*(q-.02), y-.002, z-.09*L)], .0045, col='#EFD9B4', n=4, reg=PLASTER, k=2) for q in (-.12, 0, .12, .22)]; soft(mb, (x-sg*L*.29, y-.002, z+.012), (.020, .006, .020), '#EFE6D2', 2, 0, 8, 5); soft(mb, (x-sg*L*.29, y-.006, z+.016), (.009, .005, .009), '#2E2420', 2, 0, 6, 4)
def R_(k): return .92+.08*math.sin(k*1.7)
def frieze(mb, R, w, z=1.98, fish=True):
    """Fregio: due travi ottanio intagliate a onde, in mezzo pesci arancio e onde azzurre."""
    for q, t in ((z-.17, .09), (z+.20, .15)): box(mb, R, (w/2, -.055, q), (w+.01, .09, t), SEAT, 0, bev=.018)
    n = max(1, round(w/.17)); [tube(mb, [(w*(i+j/7)/n, -.102, z+.20+.030*math.sin(6.2832*j/7+.4)) for j in range(8)], .008, .004, '#7CC0B6', 5, PLASTER, 1) for i in range(n)]
    k = max(1, round(w/.62))
    for i in range(k):
        x = w*(i+.5)/k; fish_painted(mb, x, z+.015, .34, 1 if i % 2 else -1, R.choice(('#C9683E', '#B8593A', '#D27A48')))
        for dz in (.055, -.045): tube(mb, [(x+w/k*.5+q-.10, -.052, z+dz+.012*math.sin(q*52)) for q in (.02*j for j in range(11))], .0055, .003, '#5E98AC', 5, PLASTER, 1) if x+w/k*.5+.1 < w else None
def apse_roof(rm, R, x0, xc, Y, h, zr, wood, straw, n=5, over=.26):
    """Tetto di canne con la testa tonda: due falde dritte che girano attorno al centro xc. Centine curve ottanio e puntoni di legno."""
    A = xc-x0; S = Y+over; T = 2*A+math.pi*S; k_ = (zr-h)/Y; rows = 10
    def P(t, v):                                                                                    # t = metri lungo la gronda da (x0, +Y) girando a destra
        q = S*(1-v)
        if t < A: return Vector((x0+t, q, zr-k_*q))
        if t > T-A: return Vector((x0+T-t, -q, zr-k_*q))
        a = math.pi/2-(t-A)/S; return Vector((xc+q*math.cos(a), q*math.sin(a), zr-k_*q))
    grp = lambda t: rm.g['WallBack' if t < A+S*1.25 else 'Ceiling']; N = 26
    for i in range(N):
        t0, t1 = T*i/N, T*(i+1)/N; g = grp((t0+t1)/2)
        for j in range(rows):
            with tint(g, straw, False): sheet(g, lambda u, v: P(lerp(t0, t1, u), min(1, (j+v*1.05)/rows))+Vector((0, 0, .10-.055*(1-v)-.014*math.sin(lerp(t0, t1, u)*23+j))), 10, 2, THATCH, lambda u, v: lerp(.66, .98, v), lambda u, v: (tri_wave(lerp(t0, t1, u)*1.1*(1-.6*j/rows)+j*.3), lerp(.62, 1, v)))
            for _ in range(round((t1-t0)*13*(1-.7*j/rows))+1):
                u = R.uniform(t0, t1); p = P(u, j/rows)+Vector((0, 0, .04)); e = (P(u, 0)-P(u, .2)); d = e.normalized()*R.uniform(.05, .15)+Vector((R.uniform(-.03, .03), R.uniform(-.03, .03), -.05)); t = Vector((-e.y, e.x, 0)).normalized()*R.uniform(.006, .012); r = (THATCH[0]+R.uniform(0, .95)*THATCH[2], THATCH[1]+.05*THATCH[3], THATCH[2]*.03, THATCH[3]*.4)
                with tint(g, straw, False): both(g, [p-t, p+t, p+d], [(0, 1, 2)], [uv(r, 0, 1), uv(r, 1, 1), uv(r, .5, 0)], [.85, .85, 1.05])
        with tint(g, straw): sheet(g, lambda u, v: P(lerp(t0, t1, u), v)+Vector((0, 0, .26)), 4, 2, THATCH, 1., lambda u, v: (u, v), flip=True)
        for q in (.18, .40, .62, .82): g_ = [P(lerp(t0, t1, k/3), q)-Vector((0, 0, .02)) for k in range(4)]; tube(g, g_, .034, col=wood, n=7, reg=W_PAINT[1], k=1)
        g_ = [P(lerp(t0, t1, k/3), over/S)+Vector((0, 0, .10)) for k in range(4)]; [seg(g, R, a, b, (.14, .20), SEAT) for a, b in zip(g_, g_[1:])]
    def arc(t, col, s):                                                                             # centina che si incurva dal muro al colmo
        g = grp(t); E_ = [P(t, v) for v in (over/S, .30, .52, .74, .94)]; off = (.10, .20, .21, .15, .10); Q = [p-Vector((0, 0, o)) for p, o in zip(E_, off)]; tube(g, Q, s, s*.85, col, 9, W_PAINT[1], 5)
    for i in range(n+1): [arc(max(.05, min(T-.05, t)), SEAT if i in (0,) else wood, .075) for t in (A*i/n, T-A*i/n)]
    [arc(A+math.pi*S*i/9, SEAT if i in (3, 6) else wood, .070) for i in range(1, 9)]
    g = rm.g['WallBack']; box(g, R, ((x0+xc)/2, 0, zr-.12), (A+.5, .16, .22), SEAT, 0, bev=.03); soft(g, (xc, 0, zr-.32), (.34, .34, .30), SEAT, 3, .02, 20, 12, W_PAINT[1])
    m = rm.g['WallLeft']; N = 14
    with tint(m, '#EDE4D0'):
        for a in range(N): y0, y1 = lerp(-Y-.05, Y+.05, a/N), lerp(-Y-.05, Y+.05, (a+1)/N); z = lambda y: max(h-.02, zr-k_*abs(y)+.08); quad(m, [(x0, y0, h-.03), (x0, y1, h-.03), (x0, y1, z(y1)), (x0, y0, z(y0))], PLASTER, .95, [(a/N, 0), ((a+1)/N, 0), ((a+1)/N, .5), (a/N, .5)])
    [tube(m, [(x0+.06, s_*(Y+.02), h-.05), (x0+.06, s_*Y*.62, h+(zr-h)*.44), (x0+.06, s_*Y*.30, h+(zr-h)*.76), (x0+.06, 0, zr-.06)], .085, .075, SEAT, 9, W_PAINT[1], 5) for s_ in (-1, 1)]; wave_band(m, R, 0, 0, 0) if False else None
def p_wave_bed(R, w=1.35, L=2.0):
    """Letto con testata e pediera a onde intagliate, coperta corallo a maglia."""
    mb = MB(); c = '#5E9C92'
    for y, H, k in ((-.05, .98, 3), (-L, .56, 3)):
        top = lambda x: H+.10*abs(math.sin(math.pi*k*(x/w+.5)))**.8+(.16 if H > .8 else .06)*(1-(2*x/w)**2); n = 11
        for i in range(n): x = -w/2+w*(i+.5)/n; t = top(x)-.03; box(mb, R, (x, y, (.16+t)/2), (w/n-.004, .045, t-.16), tuple_hex(c, R.uniform(.9, 1.08)), 2, bev=.008)
        tube(mb, [(-w/2+w*i/40, y, top(-w/2+w*i/40)) for i in range(41)], .034, col='#74B0A4', n=9, reg=W_PAINT[1], k=1); [spiral(mb, -w/2+w*(i+.5)/k, H-.02, .125, '#9A6A42', y-.040 if y < -1 else y-.040, .014, 1.6, (-1)**i) for i in range(k)]; [spiral(mb, -w/2+w*(i+.5)/k, H-.02, .125, '#9A6A42', y+.040, .014, 1.6, (-1)**i) for i in range(k)] if y < -1 else None
        [turn(mb, [(.045, 0, .7), (.055, .08, 1), (.040, .14, .8), (.052, H*.7, 1), (.036, H*.8, .8), (.060, H+.02, 1), (.040, H+.09, .9), (0, H+.12, 1)], '#74B0A4', (sx*(w/2+.02), y, 0), W_PAINT[1], 16) for sx in (-1, 1)]
    [box(mb, R, (sx*(w/2-.01), -L/2, .28), (.05, L-.1, .20), c, 1, bev=.016) for sx in (-1, 1)]; soft(mb, (0, -L/2, .25), (w-.08, L-.12, .34), '#EFE4CC', 5, .02, 28, 10); weave(mb, R, w+.42, L*.70, flat(0, -L*.60, .64), '#C9583E', slab(-w/2+.02, w/2-.02, -L+.04, 0, .1, .585), None, 40, 40, lambda u, v: ('#EADFC4' if v > .90 else '#C9583E' if (int(u*44)+int(v*40)) % 2 else '#B84C34'), stiff=1.)
    [cushion(mb, (x, -.30, .66), .50, q, -56, r, .17) for x, q, r in ((-w*.24, '#F2EAD6', 5), (w*.24, '#EADFC4', -6))]; cushion(mb, (.02, -.50, .66), .40, '#4E9A92', -44, 14, .14); return mb
def p_wave_wardrobe(R, w=.95, d=.52, H=1.86):
    """Armadio ottanio a due ante con le onde intagliate, pane e catino sopra."""
    mb = MB(); c = '#4E8E86'; box(mb, R, (0, -d/2, H/2+.04), (w, d, H-.10), c, 2); box(mb, R, (0, -d/2, .05), (w+.05, d+.04, .10), '#8A5E3C', 0, bev=.02); box(mb, R, (0, -d/2, H), (w+.12, d+.09, .08), '#8A5E3C', 0, bev=.024)
    for sx in (-1, 1):
        x = sx*w/4; box(mb, R, (x, -d-.012, .98), (w/2-.03, .035, 1.42), tuple_hex(c, 1.06), 2, bev=.010); box(mb, R, (x, -d-.030, 1.36), (w/2-.13, .02, .56), tuple_hex(c, .90), 2, bev=.008); box(mb, R, (x, -d-.030, .62), (w/2-.13, .02, .58), tuple_hex(c, .90), 2, bev=.008); [tube(mb, [(x+(w/2-.16)*(j/14-.5), -d-.046, z+.028*math.sin(6.2832*j/7+(0 if sx > 0 else math.pi))) for j in range(15)], .010, .007, q, 6, PLASTER, 1) for z, q in ((1.20, '#8CC8BC'), (1.29, '#74B0A4'), (1.38, '#8CC8BC'), (1.47, '#D9C08A'), (.44, '#74B0A4'), (.53, '#8CC8BC'), (.62, '#74B0A4'))]; soft(mb, (sx*.035, -d-.055, .96), (.034, .034, .034), BRASS, 2, 0, 11, 8)
        box(mb, R, (x, -d-.012, .18), (w/2-.03, .035, .14), tuple_hex(c, 1.06), 0, bev=.010); soft(mb, (x, -d-.05, .165), (.03, .03, .03), BRASS, 2, 0, 9, 6)
    z = H+.045; turn(mb, [(0, 0, .7), (.20, .004, .8), (.25, .03, 1), (.235, .035, .9), (0, .012, .6)], '#6E4A34', (-.08, -d/2, z), PLASTER, 28); loaf(mb, R, -.08, -d/2, z+.015, .30, 12); return mb
def p_long_sideboard(R, w=1.55, d=.46, h=.86):
    """Credenza bassa con cassetti e sportelli ottanio, anfore e pile di piatti."""
    mb = MB(); c = '#9A6C44'; box(mb, R, (0, -d/2, h/2), (w, d, h-.08), '#7E5838', 0); box(mb, R, (0, -d/2-.01, h), (w+.08, d+.07, .06), c, 0, bev=.018); n = 3
    for i in range(n):
        x = -w/2+w*(i+.5)/n; box(mb, R, (x, -d-.006, h-.17), (w/n-.05, .035, .17), '#4E8E86', 0, bev=.010); soft(mb, (x, -d-.042, h-.185), (.034, .034, .034), BRASS, 2, 0, 10, 7); box(mb, R, (x, -d-.006, .33), (w/n-.05, .035, .48), '#4E8E86', 2, bev=.010); box(mb, R, (x, -d-.024, .33), (w/n-.16, .02, .36), '#5E9E94', 2, bev=.008); spiral(mb, x, .33, .09, '#D9C08A', -d-.038, .007, 1.8, (-1)**i); soft(mb, (x+w/n*.36, -d-.042, .40), (.028, .028, .028), BRASS, 2, 0, 9, 6)
    z = h+.032; [[turn(mb, [(0, .002, .7), (.06, .003, .8), (.115, .014, 1), (.110, .017, .9), (.06, .008, .8), (0, .008, .8)], ('#E6DCC6', '#6E98B0', '#EDE4D0')[k % 3], (x, -d*.55, z+.013*k), PLASTER, 26) for k in range(q)] for x, q in ((-w*.42, 8), (-w*.25, 6))]
    for x, col, neck, s in ((-.06*w, '#C0623E', '#A85034', 1.), (.08*w, '#4E78A0', '#3E628A', .95), (.20*w, '#E6DCC6', '#8A5A3A', 1.08), (.33*w, '#6E4A34', '#E2D2B0', .92), (.45*w, '#B8703E', '#4E342A', 1.)):
        turn(mb, [(0, 0, .6), (.055*s, .002, .7), (.082*s, .07*s, 1), (.088*s, .13*s, 1), (.060*s, .20*s, .9)], col, (x, -d*.48, z), PLASTER, 24); turn(mb, [(.060*s, .20*s, .9), (.036*s, .24*s, .85), (.034*s, .28*s, 1), (.050*s, .31*s, 1.05), (.034*s, .305*s, .6), (0, .26*s, .3)], neck, (x, -d*.48, z), PLASTER, 24); tube(mb, [(x+.040*s, -d*.48, z+.285*s), (x+.105*s, -d*.48, z+.25*s), (x+.080*s, -d*.48, z+.15*s)], .010, col=neck, n=7, reg=PLASTER, k=4)
    return mb
def p_double_hearth(R, w=1.02, h=.84, H=4.0):
    """Focolare centrale di mattoni: due archi che si guardano dallo spigolo, nicchie della legna, piano con pentole, tubo a gomito."""
    mb = MB(); K = ('#B87A62', '#C48A70', '#A86A54', '#CE9A80', '#B08270'); s = w/2; mo = lambda u, v: in_arch(u, v-.34, .52, .36, 1., .02) if v > .34 else (abs(u) < .22 and .05 < v < .23)
    for a in range(4):
        with put(mb, 0, 0, 0, 90*a):
            brick_skin(mb, R, lambda u, v: Vector((u, -s, v)), (-s, s), (0, h), .20, .085, K, .032, .007, S_PAINT[0], mo if a in (0, 1) else None, '#6E5044')
            if a in (0, 1):
                with put(mb, 0, -s, .34): recess(mb, R, .52, .36, .40, 1., 0., '#6E4434', .4, ('#C99478', '#B8806A', '#D9A88C'), .085, .5, -.03)
                with put(mb, 0, -s+.17, .365): embers(mb, R, .38, .26, 26, .055, .9); [log(mb, R, (-.16, .05*k, .03), (.16, -.03*k, .05), .034, wob=.12, seg=1) for k in (-1, 1)]
                with put(mb, 0, -s+.18, .40): flame(mb, R, .22, .24, 4)
                with tint(mb, '#2E201A'): quad(mb, [(-.22, -s+.02, .05), (.22, -s+.02, .05), (.22, -s+.02, .23), (-.22, -s+.02, .23)], PLASTER, .5)
                [turn_log(mb, R, x, -s-.004, z, .040) for x, z in ((-.15, .09), (-.06, .09), (.04, .09), (.14, .09), (-.10, .165), (0, .165), (.10, .165))]
    stone_box(mb, R, (0, 0, h+.045), (w+.14, w+.14, .10), '#B8A08C', .03); z = h+.10; pot = lambda x, y, r, hh, c: (turn(mb, [(0, 0, .6), (r*.9, 0, .8), (r, hh*.25, 1), (r*.96, hh*.8, 1), (r*1.06, hh, 1), (r*.92, hh*.98, .8), (0, hh*.9, .5)], c, (x, y, z), PLASTER, 26))
    pot(-.26, -.24, .13, .06, '#8A4A34'); rod(mb, (-.38, -.28, z+.05), (-.58, -.36, z+.07), .013, '#5E4030'); pot(.22, -.30, .14, .05, '#4A4240'); rod(mb, (.34, -.36, z+.04), (.52, -.46, z+.06), .013, '#4A4240'); kettle(mb, R, .28, .16, z, '#7E4636'); pot(-.30, .20, .12, .15, '#5E524C'); turn(mb, [(.125, .15, .9), (.06, .185, 1), (.02, .195, .9), (.024, .215, 1), (0, .22, 1)], '#5E524C', (-.30, .20, z), PLASTER, 22)
    tube(mb, [(0, .06, z), (0, .06, 1.52), (0, .10, 1.72), (0, .28, 1.80), (0, .46, 1.90), (0, .50, 2.10), (0, .50, H)], .085, col='#6E5A50', n=16, reg=PLASTER, k=4); [turn(mb, [(.088, q, .8), (.100, q+.01, 1), (.100, q+.035, 1), (.088, q+.045, .8)], '#8A6E5E', (0, .06, 0), PLASTER, 22) for q in (z, 1.40)]; return mb
def turn_log(mb, R, x, y, z, r): turn_y_at(mb, (x, y+.02, z), r, .07, '#7E5A3E'); turn_y_at(mb, (x, y-.017, z), r*.88, .006, '#D9B078'); ring_rod(mb, (x, y-.021, z), r*.5, .002, '#A8804E', 12, 'y')
def p_wavy_rug(R, rx=1.75, ry=1.30):
    """Tappeto dal bordo a onde, fasce blu, corallo e crema annodate a mano."""
    mb = MB(); C_ = [hx(c) for c in ('#2E5A74', '#2E5A74', '#E6DCC4', '#C9583E', '#E6DCC4', '#4E8E92', '#24506A', '#D9785A', '#EADFC4', '#2E5A74')]; e = lambda a: 1+.10*math.sin(5*a+.6)+.05*math.sin(9*a)
    f = lambda u, v: (lambda a, q: Vector((rx*q*e(a)*math.cos(a), ry*q*e(a)*math.sin(a), .008+.003*(round(v*44) % 2)+.012*max(0, n3((math.cos(a)*2*q, math.sin(a)*2*q, 3), 1.6)))))(6.2832*u, max(.02, 1-v))
    def cc(u, v): a, q = 6.2832*u, 1-v; w = q+.040*math.sin(5*a+1.6+q*4)+.022*math.sin(11*a+q*7); k = (1-w)*12; return tuple(t*(.86 if round(v*44) % 2 else 1.02)*(.94+.06*math.sin(u*400)) for t in C_[int(max(0, k)) % len(C_)])
    sheet(mb, f, 150, 44, PLASTER, cc, lambda u, v: (tri_wave(u*9), tri_wave(v*3)), smooth=False); mb.s = [CLOTH_]*len(mb.v); return mb
def p_hanging_plant(R, drop=.75, s=1.):
    mb = MB(); z = -drop; soft(mb, (0, 0, z-.16*s), (.22*s, .22*s, .17*s), R.choice(('#B8683E', '#8A5A3E', '#A87848')), 3, .02, 18, 10); [tube(mb, [(0, 0, 0), (.09*s*math.cos(a), .09*s*math.sin(a), z)], .005, col=ROPE, n=4, reg=PLASTER, k=1) for a in (.3, 2.4, 4.5)]
    for _ in range(16):
        a = R.uniform(0, 6.283); q, l = R.uniform(.05, .10)*s, R.uniform(.18, .55)*s; P = [Vector((q*.5*math.cos(a), q*.5*math.sin(a), z)), Vector(((q+.09*s)*math.cos(a), (q+.09*s)*math.sin(a), z+.05*s)), Vector(((q+.14*s)*math.cos(a), (q+.14*s)*math.sin(a), z-l*.4)), Vector(((q+.12*s)*math.cos(a+.2), (q+.12*s)*math.sin(a+.2), z-l))]; tube(mb, P, .005, .003, '#6E8A3E', 4, PLASTER, 3)
        for i in range(9): t = (i+.5)/9*3; k = min(2, int(t)); p = P[k].lerp(P[k+1], t-k); leaf_to(mb, R, p, p+Vector((R.uniform(-.06, .06), R.uniform(-.06, .06), R.uniform(-.055, .01)))*s, ('#6E9A44', '#86AE54', '#567E36'))
    mb.hung = True; return mb
def p_pillow(R, col, w=.42, deco=None):
    mb = MB(); cushion(mb, (0, 0, 0), w, col, -64, R.uniform(-9, 9), .14); return mb
def marsh_smoke_home(R):
    rm = Room('marsh_smoke_home'); x0, xc, Y, h, zr = -3.6, 1.2, 2.4, 2.4, 4.4; b = rm.g['Base']; W_ = '#EDE4D0'; X = 3.6; arc_ = [(xc+Y*math.cos(math.radians(a)), Y*math.sin(math.radians(a))) for a in range(-90, 91, 9)]; B = [(x0, -Y)]+arc_+[(x0, Y)]
    fl_planks(b, R, B, .215, ('#A8804E', '#B88E5A', '#946E42', '#C09A66')); rim(rm, R, B, '#7E5E44'); poly_box(rm, B, h); [pole(b, R, (x, y, -.62), (x, y, -.02), .11, '#75644F') for x, y in B[::3]]
    F = wall_frames(x0, xc, -Y, Y); wins = (('WallFront', 3.35, 1.0),)
    for g, bare in (('WallBack', ((2.15, 1.36, .5, .5),)), ('WallLeft', ((.42, 1.0, .45, .6),)), ('WallFront', ((4.4, .55, .5, .42),))):
        x, y, rz, w = F[g]; m = rm.g[g]
        with put(m, x, y, 0, rz):
            mud(m, R, w, h, W_, bare); frieze(m, R, w); [pole(m, R, (q, -.05, -.02), (q, -.05, h), .085, SEAT, .06) for q in ((.06, w-.06) if g != 'WallBack' else (.06, w*.5, w-.02))]
            if g == 'WallFront': door_in(m, R, xc-.19, 1.0, 1.80, SEAT, False, SEAT); window_in(m, R, 3.35, 1.0, .74, .74, SEAT, muntins=(1, 1))
    curved_wall(rm, Y, Y, h, W_, ((-90, 90),), xc, 0., front=(270, 306))
    for i in range(12):
        a = -90+15*(i+.5); g = rm.g[side(a) if a > -54 else 'WallFront']; w = 2*Y*math.tan(math.radians(7.5))
        with put(g, xc), on_in(g, Y+.005, a), put(g, -w/2): frieze(g, R, w)
    for a in (58, 27, -4, -35):
        g = rm.g[side(a)]
        with put(g, xc), on_in(g, Y-.01, a): window_in(g, R, 0, .95, .62, .45, SEAT, muntins=(1, 1)); arch_light(g, R, 0, 1.44, .31, SEAT)
    for a in (73, 42.5, 11.5, -19.5, -52): g = rm.g[side(a)]; q = math.radians(a); pole(g, R, (xc+(Y-.05)*math.cos(q), (Y-.05)*math.sin(q), -.02), (xc+(Y-.05)*math.cos(q), (Y-.05)*math.sin(q), h), .070, SEAT, .06)
    apse_roof(rm, R, x0, xc, Y, h, zr, '#8E6644', '#C4B48C')
    m = MB(); [oar(m, R, (s_*.95, -.05-.03*(s_ > 0), .10), (-s_*.62, -.05-.03*(s_ > 0), 1.12), '#A87C54', q) for s_, q in ((-1, '#C9583E'), (1, '#4E78A0'))]; lash(m, (0, -.07, .72), .055, (0, 1, 0), 4); on_wall(rm, F, 'WallLeft', m, 2.4, h+.12, .05, False); on_wall(rm, F, 'WallLeft', p_shell_wreath(R), 2.4, h+1.05, .14, False)
    on_wall(rm, F, 'WallLeft', p_wave_bed(R), 3.15, out=.08); on_wall(rm, F, 'WallLeft', p_nightstand(R), 2.08, out=.32); on_wall(rm, F, 'WallBack', p_wave_wardrobe(R), 2.52, out=.06); s_ = p_reed_screen(R); rm.put(s_, -1.62, 1.72, 264); on_wall(rm, F, 'WallBack', p_desk(R), 3.55, out=.36); rm.put(p_reed_chair(R, '#8A5E3C', '#C9583E'), 3.50+x0, 1.38, 10)
    rm.put(p_long_sideboard(R), xc+.42, Y-.10, -4); on_wall(rm, F, 'WallBack', p_shelf(R, 1.05, 2, .22, .30, '#8A5E3C', fill_pots(('#C0623E', '#4E78A0', '#E6DCC6', '#4E8E86'))), 3.62, 1.34, .05, False)
    rm.put(p_curved_bench(R, 2.28, -58, 38, SEAT, ('#C9583E', '#EADFC4', '#3E628A', '#D9785A')), xc, 0)
    m = p_round_table(R, .44, .72, '#A87848'); z = .72; [bowl(m, x, y, z, .07, c) for x, y, c in ((.22, .12, '#E6DCC6'),)]; candlestick(m, R, 0, .06, z, .12); plant(m, R, .12, .26, z, .32); box(m, R, (-.16, -.14, z+.012), (.24, .18, .022), '#8A5A38', bev=.006, rot=Matrix.Rotation(.3, 4, 'Z')); [soft(m, (-.24+.055*i, -.19+.05*j+.016*i, z+.024), (.036, .036, .028), '#EFE4CC', 2.2, 0, 9, 6) for i in range(4) for j in range(3)]; clay_mug(m, R, .22, -.16, z, SEAT, 20); rm.put(m, xc+1.05, -.12, solid=.72)
    rm.put(p_wavy_rug(R), .12, -.12, 4, .003, solid=False); rm.put(p_double_hearth(R), -.02, .14, -45+0, solid=.86); rm.put(p_footstool(R), .98, -.86); m = MB(); jug(m, R, 0, 0, 0, BRASS, .34); rm.put(m, 1.05, 1.05)
    m = p_ring_chandelier(R, .50, .95, 8); m.hung = True; rm.put(m, .75, -.05, 0, zr-.22, 'Ceiling', False)
    on_wall(rm, F, 'WallFront', p_washstand(R), 2.25, out=.32); rm.put(p_barrel(R, .20, .44), -1.62, -2.02) if False else None; on_wall(rm, F, 'WallFront', p_trunk(R, .85, .46, .48, '#4E8E86', BRASS, BRASS), 4.20, out=.32); on_wall(rm, F, 'WallLeft', p_washbench(R), .95, out=.06)
    for a, q in ((42.5, .52), (11.5, .60), (-19.5, .50)): t = math.radians(a); rm.put(p_hanging_plant(R, q, .85), xc+2.02*math.cos(t), 2.02*math.sin(t), 0, h+.02, 'Ceiling', False)
    [on_wall(rm, F, 'WallLeft', p_hanging_food(R, .5, k), t, 1.66, .06, False) for t, k in ((1.55, ('herb', 'garlic')), (4.45, ('herb', 'herb')))]; on_wall(rm, F, 'WallBack', p_wall_lantern(R), 4.40, 1.74, .06, False); on_wall(rm, F, 'WallBack', p_framed_boat(R), .85, 1.30, .06, False)
    m = MB(); reed_basket(m, R, 'bowl', 0, 0, 0, 1.3); [yarnball(m, R, .06*math.cos(a), .06*math.sin(a), .07, .07, c) for a, c in ((0, SEAT), (2.1, '#C9583E'), (4.2, '#EADFC4'))]; rm.put(m, -3.18, -.92)
    rm.light('omni', (.38, -.62, .62), '#FF8A3A', 1.0, 4.2, True); rm.light('omni', (.72, .10, 2.35) if False else (.75, -.05, 2.62), '#FFB45E', 2.0, 6.2); rm.light('omni', (-3.25, -.32, 1.12), '#FFB45E', .3, 3.2, True); rm.light('omni', (.80, 1.95, 1.48), '#FFB45E', .8, 3.2); rm.light('omni', (2.25, -.05, 1.12), '#FFB45E', .8, 2.6, True); rm.light('omni', (-1.9, -.6, 1.9), '#FFB45E', .8, 4.2)
    rm.exits += [dict(to='outside', at=[.19, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.19, .05, Y-.62], cam='corner', sky=2.4); return rm
def arch_light(mb, R, x, z, r, col):
    """Lunetta sopra la finestra: vetro ad arco, raggi e cornice curva."""
    n = 16; P = [(x+r*math.cos(math.pi*i/n), z+r*math.sin(math.pi*i/n)) for i in range(n+1)]
    with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(x, -.045, z)]+[(a, -.045, b) for a, b in P], [(0, i+1, i+2)[::1] for i in range(n)], [(0, 0)]*(n+2), [(.93, .96, .97)]*(n+2))
    for i in range(10): a, b = math.pi*i/10, math.pi*(i+1)/10; c = lambda q, t: (x+q*math.cos(t), -.075, z+q*math.sin(t)); seg(mb, R, c(r+.045, a-.02), c(r+.045, b+.02), (.105, .15), col, .015)
    [seg(mb, R, (x, -.075, z), (x+r*math.cos(t), -.075, z+r*math.sin(t)), (.035, .05), col, .006) for t in (math.pi*.25, math.pi*.5, math.pi*.75)]
def p_washbench(R, w=.95, d=.42, h=.62):
    """Panca del bucato: brocca nel catino, panni, secchio sotto."""
    mb = MB(); [box(mb, R, (0, -d*(i+.5)/3, h), (w, d/3-.004, .05), R.choice(('#9A6C44', '#8A5E3C')), 0, bev=.012) for i in range(3)]; [box(mb, R, (sx*(w/2-.06), y, h/2), (.06, .06, h), '#7E5838', 2) for sx in (-1, 1) for y in (-.05, -d+.05)]; box(mb, R, (0, -d/2, .16), (w-.10, d-.08, .03), '#7E5838', 0); z = h+.026
    turn(mb, [(0, 0, .6), (.09, .004, .8), (.17, .06, 1), (.185, .075, 1.05), (.165, .065, .8), (.085, .014, .6), (0, .012, .6)], '#D9E0DC', (-.22, -d/2, z), PLASTER, 30); turn(mb, [(0, .01, .6), (.055, .01, .8), (.080, .09, 1), (.052, .17, .9), (.040, .21, .9), (.056, .25, 1.05), (.040, .245, .6), (0, .20, .4)], '#5E8AA8', (-.22, -d/2, z), PLASTER, 26); tube(mb, [(-.17, -d/2, z+.23), (-.11, -d/2, z+.19), (-.145, -d/2, z+.10)], .010, col='#5E8AA8', n=7, reg=PLASTER, k=4)
    weave(mb, R, .34, .52, flat(.22, -d/2-.10, z+.05, 8), '#E9DFC8', slab(.0, .5, -d, 0, z-.1, z), None, 22, 34, stripes('#E9DFC8', '#C9583E', 6, .15, 1), stiff=1.); merge(mb, p_bucket(R, .13, .22), -.20, -d/2, .176); return mb
ROOMS.update(marsh_oldest_house=marsh_oldest_house, marsh_fisher_cabin=marsh_fisher_cabin, marsh_cobbler_cabin=marsh_cobbler_cabin, marsh_watch_room=marsh_watch_room, marsh_smoke_hall=marsh_smoke_hall, marsh_smoke_home=marsh_smoke_home)
THEME_OF.update(marsh_oldest_house='bed', marsh_fisher_cabin='bed', marsh_cobbler_cabin='store', marsh_watch_room='bed', marsh_smoke_hall='store', marsh_smoke_home='inn')
