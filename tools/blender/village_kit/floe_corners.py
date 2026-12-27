# ---------- The Floe: attrezzi piccoli (tavola dettagli 2) e angoli vissuti (tavola dettagli 3)
FC_HEMP, FC_LEATH, FC_HIDE, FC_WOOD = '#A8865A', '#5A4230', ('#A8855E', '#8E6E4C', '#B89A72'), ('#8A6A46', '#6E5236', '#A8906A')
def fc_coil(mb, R, x, y, z, r, turns=3, col=FC_HEMP, t=.018):
    """Matassa di corda posata, a spire sovrapposte."""
    m = L3(18, 12, 8)
    cord(mb, [Vector((x+math.cos(6.2832*i/m)*r*(1-.10*i/(m*turns)), y+math.sin(6.2832*i/m)*r*.8*(1-.10*i/(m*turns)), z+t*1.4*i/m)) for i in range(m*turns+1)], t, col)
def fc_ring(mb, c, u, v, a, b, t, col, p=1.):
    """Anello chiuso sul piano u,v; p < 1 lo squadra."""
    c, u, v = Vector(c), Vector(u), Vector(v); m = L3(24, 14, 8); s = lambda q: math.copysign(abs(q)**p, q)
    cord(mb, [c+u*a*s(math.cos(6.2832*i/m))+v*b*s(math.sin(6.2832*i/m)) for i in range(m+1)], t, col)
def fc_lamp(mb, R, p, s=1.):
    """Lanterna di ferro col vetro acceso, appesa o posata (p = base)."""
    p = Vector(p)
    with tint(mb, '#34302C'):
        lathe(mb, [(0, 0, .6), (.09*s, .01*s, .9), (.085*s, .04*s, 1), (0, .05*s, .8)], PLASTER, tuple(p), n=L3(10, 8, 6))
        lathe(mb, [(.095*s, .19*s, .8), (.04*s, .26*s, 1), (0, .28*s, .8)], PLASTER, tuple(p), n=L3(10, 8, 6))
    ball(mb, R, p+Vector((0, 0, .12*s)), .068*s, '#FFC860', 1.8, n=L3(9, 7, 5))
    for i in range(4):
        d = polar(.075*s, 45+90*i); cord(mb, [p+d+Vector((0, 0, .04*s)), p+d+Vector((0, 0, .20*s))], .009*s, '#34302C')
    fc_ring(mb, p+Vector((0, 0, .31*s)), (1, 0, 0), (0, 0, 1), .035*s, .035*s, .007*s, '#34302C')
def fc_snow(mb, R, pts):
    for x, y, rx, ry, h in pts: snow_heap(mb, R, x, y, rx, ry, h, R.uniform(0, 180))
def floe_harpoon_float(R):
    """Arpione da lancio con punta d'osso, sagola in matassa e galleggiante di pelle cucita con l'osso di ritegno."""
    mb = MB(); a, b = Vector((-.95, -.10, .05)), Vector((.72, .02, .36))
    woody(mb, R, [a, a.lerp(b, .5), b], .032, .030, FC_WOOD[0], n=9, tip=False)
    with put(mb, b.x, b.y, b.z, 4, 0, 80): head(mb, R, 0, 'bone')
    d = (b-a).normalized()
    for t in (.62, .97): fl_lash(mb, a.lerp(b, t), d, .045, 6, .012, FC_HEMP)
    ball(mb, R, (.50, .26, .23), .25, '#8C8272', n=L3(16, 11, 7), rough=.02)
    fc_ring(mb, (.50, .26, .23), (1, 0, 0), (0, 0, 1), .253, .253, .007, '#4A3A2C')
    fc_coil(mb, R, .05, -.30, .012, .22, 3)
    cord(mb, [a.lerp(b, .62), Vector((.35, -.18, .03)), Vector((.25, -.30, .03))], .016, FC_HEMP)
    cord(mb, [Vector((-.14, -.30, .03)), Vector((.0, .02, .02)), Vector((.28, .22, .06))], .016, FC_HEMP)
    painted(mb, M_BONE, lambda: bone(mb, R, [(.66, .02, .03), (.78, -.08, .03), (.88, -.18, .03)], (.032, .018, .032), TUSK, seg=3))
    cord(mb, [Vector((.62, .14, .10)), Vector((.74, -.04, .04))], .011, FC_HEMP)
    ice_spike(mb, R, (.82, .14, -.04), .18, .09, (.2, .1), zr=(-.1, .24))
    return mb, []
def floe_fishing_set(R):
    """Canna di legno ricurva su due forcelle, mulinello d'osso, lenza e pesciolino intagliato, con la matassa di scorta."""
    mb = MB(); P = [Vector(p) for p in ((-.85, 0, .14), (-.45, 0, .42), (.0, 0, .66), (.45, 0, .80), (.90, 0, .80))]
    woody(mb, R, P, .030, .008, FC_WOOD[0], n=8, tip=False)
    for x, h in ((-.62, .27), (-.05, .60)):
        woody(mb, R, [(x, 0, -.06), (x+.01, 0, h)], .032, .026, FC_WOOD[1], n=8, tip=False)
        for sg in (-1, 1): woody(mb, R, [(x, 0, h-.03), (x, sg*.07, h+.09)], .022, .012, FC_WOOD[1], n=7, tip=False)
    for p, q in zip(P, P[1:]): fl_lash(mb, p.lerp(q, .5), q-p, .026, 4, .007, FC_HEMP)
    with put(mb, -.55, -.05, .34, 0, 90): 
        with tint(mb, '#C8C0AC'): lathe(mb, [(0, -.03, .8), (.07, -.025, 1), (.045, 0, .7), (.07, .025, 1), (0, .03, .8)], PLASTER, n=L3(12, 8, 6))
    cord(mb, [Vector((-.55, -.05, .36))]+[p+Vector((0, -.01, -.045)) for p in P[2:]], .004, '#D8CCB0')
    cord(mb, sag((.90, -.01, .76), (.66, -.22, .05), -.08), .004, '#D8CCB0')
    painted(mb, M_BONE, lambda: (bone(mb, R, [(.42, -.28, .045), (.54, -.25, .05), (.66, -.22, .045)], (.012, .050, .020), TUSK, seg=4, flat=.55), bone(mb, R, [(.34, -.34, .04), (.43, -.28, .045), (.36, -.22, .04)], (.006, .020, .006), TUSK, seg=3)))
    ball(mb, R, (.60, -.262, .065), .012, '#2A2420', n=6)
    cord(mb, [Vector((.55, -.26, .03)), Vector((.56, -.31, .012)), Vector((.60, -.32, .012)), Vector((.60, -.29, .025))], .006, '#4A4440')
    fc_coil(mb, R, -.30, -.28, .012, .10, 3, t=.012)
    fc_snow(mb, R, [(-.62, .02, .16, .13, .07), (-.05, .02, .16, .13, .07)])
    return mb, []
def floe_scraper_frame(R):
    """Telaietto a capanna per raschiare le pelli, alto 0,9 m, con la pelle legata e il raschiatoio appoggiato."""
    mb = MB()
    for x in (-.52, .52):
        for sg in (-1, 1): woody(mb, R, [(x+sg*.01, sg*.36, -.04), (x, -sg*.07, .92)], .032, .026, FC_WOOD[0 if sg < 0 else 2], n=8, tip=False)
        fl_lash(mb, (x, 0, .81), (1, 0, 0), .048, 5, .012, FC_HEMP); woody(mb, R, [(x, -.28, .16), (x, .28, .16)], .024, .022, FC_WOOD[1], n=7, tip=False)
    woody(mb, R, [(-.64, 0, .84), (.64, 0, .85)], .032, .030, FC_WOOD[2], n=8, tip=False)
    pelt(mb, R, lambda u, v: Vector((lerp(-.40, .40, u)*(1+.10*(1-v)), -.035-.24*(1-v)-.035*math.sin(u*3.14)*math.sin(v*3.14), .83-.60*(1-v)+.04*math.sin(u*3.14)*(1-v))), FC_HIDE[0], k=8, h=.05)
    for x in (-.40, .40): cord(mb, [Vector((x*1.1, -.28, .24)), Vector((x*1.3, -.24, .16))], .010, FC_HEMP)
    blade_flat(mb, R, [(-.82, .0), (-.64, -.02), (-.56, .18), (-.70, .22)], .016, '#8A929C', M_BONE)
    painted(mb, M_BONE, lambda: bone(mb, R, [(-.63, 0, .20), (-.57, -.01, .34), (-.52, 0, .46)], (.040, .026, .040), TUSK, seg=4))
    fc_coil(mb, R, .66, -.30, .012, .09, 3, t=.012)
    return mb, [((-.62, -.38, 0), (.62, .38, .86), 'rot', 0)]
def floe_anchor(R):
    """Ancora da banchisa: fusto di legno, ceppo legato, due marre di ferro scuro, cima con la maniglia d'osso."""
    mb = MB()
    with put(mb, 0, 0, .09, 0, 90):
        woody(mb, R, [(-.55, 0, 0), (0, 0, 0), (.62, 0, 0)], .065, .055, FC_WOOD[1], n=10, tip=False)
        for sg in (-1, 1):
            blade_flat(mb, R, [(-.60, -.07*sg), (-.56, .20*sg), (-.32, .48*sg), (-.04, .52*sg), (-.26, .38*sg), (-.38, .22*sg), (-.40, .06*sg)][::sg], .035, '#4C4E54', M_BONE)
    woody(mb, R, [(.42, -.38, .13), (.42, .38, .13)], .040, .040, FC_WOOD[0], n=8, tip=False)
    for x in (-.02, .14, .42): fl_lash(mb, (x, 0, .09), (1, 0, 0), .085, 6, .016, FC_HEMP)
    fc_ring(mb, (.69, 0, .09), (1, 0, 0), (0, 1, 0), .08, .08, .020, '#4C4E54')
    cord(mb, [Vector(p) for p in ((.76, 0, .08), (.86, -.14, .02), (.72, -.32, .02), (.82, -.46, .02))], .022, FC_HEMP)
    painted(mb, M_BONE, lambda: bone(mb, R, [(.70, -.50, .035), (.82, -.46, .035), (.94, -.42, .035)], (.034, .022, .034), TUSK, seg=3))
    fc_snow(mb, R, [(-.45, .30, .25, .18, .07)])
    return mb, []
def floe_harness(R):
    """Imbracatura da slitta posata a terra: due collari imbottiti di pelo, cinghie incrociate e anelli di ferro."""
    mb = MB()
    for c, a, b in (((-.30, 0, .05), .34, .28), ((.34, .06, .09), .26, .24)):
        fc_ring(mb, c, (1, 0, 0), (0, 1, .10), a, b, .042, FC_LEATH, .85); fc_ring(mb, c, (1, 0, 0), (0, 1, .10), a*.86, b*.83, .022, FL_TUFT, .85)
        for i in range(10): t = 6.2832*i/10; ball(mb, R, (c[0]+a*math.cos(t), c[1]+b*math.sin(t), c[2]+.045), .012, '#C8B890', n=6)
    for p, q in (((-.52, .20, .09), (.34, -.16, .10)), ((-.50, -.20, .09), (.34, .28, .12)), ((.60, .06, .09), (.86, .02, .03))):
        cord(mb, sag(p, q, -.07), .030, FC_LEATH)
    for p in ((-.06, .02, .17), (.62, .06, .11), (.88, .02, .04)): fc_ring(mb, p, (1, 0, 0), (0, 1, 0), .055, .055, .012, '#7C808A')
    cord(mb, [Vector((.93, .02, .03)), Vector((1.04, -.14, .015)), Vector((.90, -.28, .015)), Vector((1.02, -.40, .015))], .017, FC_HEMP)
    return mb, []
def fc_snowshoe(mb, R, x, y, z, rz, rx):
    with put(mb, x, y, z, rz, rx):
        pts = [Vector((.17*math.sin(a)*(1-.28*math.cos(a))*1.0, 0, .42-.42*math.cos(a)*1.0)) for a in (6.2832*i/L3(24, 14, 10) for i in range(L3(24, 14, 10)+1))]
        cord(mb, pts, .024, FC_WOOD[0])
        for k in range(L3(9, 6, 3)):
            for sg in (-1, 1): cord(mb, [Vector((-.14, 0, .12+.09*k*(9/L3(9, 6, 3))*.8)), Vector((.14, 0, .12+.09*k*(9/L3(9, 6, 3))*.8+sg*.14))], .005, '#C8B48C')
        for zz in (.32, .52): cord(mb, [Vector((-.16, -.025, zz)), Vector((0, -.055, zz+.01)), Vector((.16, -.025, zz))], .028, FC_LEATH)
        fc_ring(mb, (0, -.045, .42), (1, 0, 0), (0, 0, 1), .075, .09, .016, FL_TUFT)
        painted(mb, M_BONE, lambda: bone(mb, R, [(0, 0, .83), (0, 0, .91), (.02, 0, .97)], (.024, .018, .028), TUSK, seg=3))
def floe_snowshoes(R):
    """Paio di racchette da neve di legno e tendine, appoggiate a un paletto nella neve."""
    mb = MB()
    woody(mb, R, [(0, .20, -.08), (.02, .18, .55), (0, .19, .92)], .055, .045, FC_WOOD[1], n=9, tip=False); fl_lash(mb, (.01, .185, .72), (0, 0, 1), .06, 5, .012, FC_HEMP)
    for x, rz in ((-.22, 8), (.22, -10)): fc_snowshoe(mb, R, x, -.06, .0, rz, -14)
    fc_snow(mb, R, [(0, .14, .40, .24, .09)])
    return mb, [((-.4, -.1, 0), (.4, .3, .9), 'rot', 0)]
def floe_bow_drill(R):
    """Trapano da fuoco ad arco: asse annerita, fuso col capo d'osso, arco teso, esca e cenere."""
    mb = MB()
    with tint(mb, '#6E5236'): plank(mb, R, (.04, 0, .045), (.70, .22, .07), long=0)
    woody(mb, R, [(-.14, 0, .08), (-.14, 0, .50)], .032, .030, FC_WOOD[0], n=9, tip=False)
    painted(mb, M_BONE, lambda: bone(mb, R, [(-.14, 0, .48), (-.14, 0, .55), (-.14, 0, .61)], (.050, .038, .062), TUSK, seg=4))
    B = [Vector(p) for p in ((-.30, -.02, .48), (.04, -.02, .56), (.30, -.04, .46), (.40, -.06, .28), (.46, -.08, .04))]
    woody(mb, R, B, .028, .022, FC_WOOD[1], n=8, tip=False)
    cord(mb, [B[0], Vector((-.175, -.035, .34)), Vector((-.10, -.035, .31)), B[-1]+Vector((0, 0, .03))], .009, FC_HEMP)
    for p in (B[0], B[-1]): fl_lash(mb, p, (1, 0, 0), .034, 3, .009, FC_HEMP)
    for i in range(L3(70, 30, 8)):
        x, y = R.gauss(-.30, .08), R.gauss(-.10, .06); lam(mb, Vector((x, y, .015)), Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0, .4))), R.uniform(.04, .09), .012, hx(R.choice(('#8A6A46', '#3A322C', '#6E6660'))), 1.)
    for x, c in ((.14, '#1E1A18'), (-.14, '#2A2420')): ball(mb, R, (x, 0, .082), .045, c, n=8, rough=.3)
    return mb, []
def floe_needle_kit(R):
    """Astuccio di pelle aperto con gli aghi d'osso infilati, gomitolo di tendine e tavoletta incisa."""
    mb = MB()
    pelt(mb, R, lambda u, v: Vector(((u-.5)*.80, (v-.5)*.55, .018+.006*math.sin(u*9)*math.sin(v*7))), FC_HIDE[1], k=12, h=.035)
    for i in range(8):
        x = -.27+.075*i; l = R.uniform(.26, .38)
        painted(mb, M_BONE, lambda: bone(mb, R, [(x, -l*.55, .046), (x+.02, 0, .052), (x+.035, l*.45, .048)], (.004, .011, .016), TUSK, seg=3))
    cord(mb, [Vector((-.32+.08*i, .03+.006*(i % 2), .052+.012*(i % 2))) for i in range(9)], .011, FC_LEATH)
    for k in range(L3(6, 4, 2)): fc_ring(mb, (-.48, -.28, .06), polar(1, 30*k), (0, math.sin(k)*.6, 1), .055, .055, .009, FC_HEMP)
    cord(mb, [Vector((-.43, -.29, .02)), Vector((-.30, -.36, .012)), Vector((-.20, -.33, .012))], .006, FC_HEMP)
    painted(mb, M_BONE, lambda: bone(mb, R, [(.28, -.36, .035), (.40, -.33, .035), (.52, -.30, .035)], (.042, .036, .042), '#C8B48C', seg=3, flat=.5))
    for k in range(3): cord(mb, [Vector((.36+.04*k, -.36+.01*k, .06)), Vector((.37+.04*k, -.31+.01*k, .06))], .004, '#4A3A2C')
    return mb, []
def floe_snow_goggles(R):
    """Due paia di occhiali da neve di legno a fessura, orlati di pelo, col laccio, su una pietra piatta."""
    mb = MB(); stone_(mb, R, (0, 0, .07), (.72, .46, .16), 8, '#8A94A4')
    for x, y, rz in ((-.15, .05, 14), (.14, -.07, -18)):
        with put(mb, x, y, .22, rz, -28):
            for sg in (-1, 1):
                with tint(mb, '#8A7458'): sheet(mb, lambda u, v: (lambda a, k: Vector((sg*.066+math.cos(a)*.072*k, -.022*(1-k*k), math.sin(a)*.048*k)))(6.2832*u, v), L3(16, 10, 6), L3(3, 2, 1), PLASTER, lambda u, v: .8+.3*v)
                fc_ring(mb, (sg*.066, 0, 0), (1, 0, 0), (0, 0, 1), .074, .050, .012, FL_TUFT, .8)
                cord(mb, [Vector((sg*.066-.038, -.028, 0)), Vector((sg*.066+.038, -.028, 0))], .006, '#14100E')
            cord(mb, [Vector((-.01, -.01, .01)), Vector((.01, -.01, .01))], .012, FC_LEATH)
            cord(mb, [Vector((-.136, 0, 0)), Vector((-.17, .09, -.03)), Vector((0, .15, -.05)), Vector((.17, .09, -.03)), Vector((.136, 0, 0))], .006, FC_HEMP)
    cord(mb, sag((.28, -.03, .18), (.42, -.22, .02), -.04), .007, FC_HEMP)
    painted(mb, M_BONE, lambda: bone(mb, R, [(.36, -.24, .025), (.43, -.22, .025), (.50, -.20, .025)], (.022, .016, .022), TUSK, seg=3))
    return mb, []
def floe_knives(R):
    """Ceppo con sopra il coltello di ghiaccio e lo scalpello dal filo scuro, col manico d'osso e il ciuffo."""
    mb = MB()
    woody(mb, R, [(0, 0, -.04), (0, 0, .20), (0, 0, .38)], .34, .31, FC_WOOD[1], n=14, groove=.16, tip=False)
    with tint(mb, '#A8906A'): lathe(mb, [(.29, .36, .9), (.28, .40, 1), (.14, .40, .85), (0, .40, 1)], PLASTER, n=L3(16, 11, 7))
    for y, rz, pts, col, slot in ((-.09, -8, [(-.02, -.05), (.36, -.06), (.52, .03), (.30, .08), (-.02, .06)], None, None), (.11, 12, [(-.02, -.05), (.34, -.05), (.42, .05), (-.02, .05)], '#5C6670', M_BONE)):
        with put(mb, -.02, y, .425, rz):
            with put(mb, 0, 0, 0, 0, -90): blade_flat(mb, R, pts, .016, col, slot)
            painted(mb, M_BONE, lambda: bone(mb, R, [(-.34, 0, .01), (-.18, 0, .008), (-.02, 0, .006)], (.050, .030, .038), TUSK, seg=4))
            fl_lash(mb, (-.14, 0, .008), (1, 0, 0), .042, 8, .008, FC_HEMP); fl_tuft(mb, R, (-.04, -.02, .0), (.1, -1, -.6), .10)
    fc_coil(mb, R, .46, -.22, .012, .10, 3, t=.012); fc_snow(mb, R, [(-.20, .24, .26, .18, .10)])
    return mb, [((-.34, -.34, 0), (.34, .34, .42), 'rot', 0)]
def floe_sled_berth(R):
    """Giaciglio su slitta, 2,7 m: pattini curvi, pelli sovrapposte, coperte blu, rotoli in testa e in fondo, pelle stesa davanti."""
    mb = MB(); runners(mb, R, 0, 2.3, 1.05)
    for i in range(6):
        with tint(mb, R.choice(WOOD_B)): plank(mb, R, (0, -.42+.168*i, .23), (1.95, .16, .05), long=0)
    for y in (-.53, .53):
        woody(mb, R, [(-1.30, y, .30), (-1.0, y, .46), (0, y, .42), (1.0, y, .46), (1.36, y, .62)], .045, .040, FC_WOOD[2], n=9, tip=False)
        for x in (-.95, -.32, .32, .95): woody(mb, R, [(x, y, .10), (x, y, .46)], .028, .028, FC_WOOD[1], n=8, tip=False); fl_lash(mb, (x, y, .42), (0, 0, 1), .045, 4, .010, FC_HEMP)
    fl_cushion(mb, R, (0, 0, .35), 1.95, 1.0, .20, '#A89478', 600)
    for x0, x1, col, z in ((-.55, .45, '#7A5A40', .455), (-.05, .75, DEEP, .472), (.45, 1.0, '#A89478', .488)):
        pelt(mb, R, lambda u, v: Vector((lerp(x0, x1, u)+.05*math.sin(v*7), lerp(-.62, .62, v), z+.012*math.sin(u*8+v*6)-max(0, abs(v-.5)-.38)*1.6)), col, k=7, h=.08)
    roll(mb, R, (-.83, .06, .58), .82, .15, FC_HIDE[2], rz=92); roll(mb, R, (-.55, .02, .53), .66, .10, '#D8D0BC', rz=84)
    roll(mb, R, (.80, .16, .58), .52, .11, FC_HIDE[0], rz=20); roll(mb, R, (.92, -.18, .57), .44, .10, '#D8D0BC', rz=-30)
    pelt(mb, R, lambda u, v: Vector((lerp(-.8, .7, u)+.1*math.sin(v*9), lerp(-1.22, -.62, v)+.08*math.sin(u*11), .025)), '#6E503A', k=11, h=.10)
    fc_snow(mb, R, [(1.30, .30, .30, .24, .12), (-1.25, -.34, .28, .2, .09)])
    return mb, [((-1.35, -.6, 0), (1.4, .6, .55), 'rot', 0)]
def floe_snow_nook(R):
    """Angolo riparato: muro di neve a L, 3,8 x 2,4 m, con ritti e traverse, mazzuolo, mestolo e cannocchiale appesi. Aperto verso -Y e -X."""
    mb = MB()
    for i in range(7): snow_heap(mb, R, -1.65+.56*i, .80, .52, .34, 1.02+R.uniform(-.08, .08))
    for i in range(3): snow_heap(mb, R, 1.80, .30-.55*i, .34, .50, .92-.14*i)
    for x, y, h in ((-1.85, .48, 1.75), (-.30, .44, 1.62), (.95, .46, 1.50), (1.50, -.45, 1.15)):
        woody(mb, R, [(x, y, -.05), (x+R.uniform(-.04, .04), y, h*.55), (x+.02, y, h)], .085, .065, R.choice(('#8A7A68', '#A8987C')), n=10, groove=.24, frost=.3, tip=False)
    for z0, z1 in ((1.32, 1.24), (.98, .90)):
        woody(mb, R, [(-2.02, .40, z0), (-.3, .36, (z0+z1)*.5), (1.12, .38, z1)], .055, .05, '#8A7A68', n=9, frost=.3, tip=False)
    for x, y in ((-1.85, .48), (-.30, .44), (.95, .46)): fl_lash(mb, (x, y-.02, 1.27), (0, 0, 1), .095, 5, .020, FC_HEMP)
    cord(mb, [Vector((-1.05, .30, 1.30)), Vector((-1.05, .26, 1.05))], .012, FC_LEATH)
    woody(mb, R, [(-1.05, .26, 1.08), (-1.05, .25, .62)], .026, .024, FC_WOOD[0], n=8, tip=False)
    with tint(mb, '#4C4E54'): plank(mb, R, (-1.05, .25, .60), (.28, .11, .13), long=0)
    cord(mb, [Vector((-.70, .30, 1.28)), Vector((-.70, .27, 1.10))], .010, FC_LEATH); woody(mb, R, [(-.70, .27, 1.12), (-.70, .27, .76)], .018, .018, FC_WOOD[2], n=7, tip=False)
    bowl(mb, R, -.70, .27, .66, .09, '#6A4C32')
    cord(mb, sag((.40, .30, 1.22), (.64, .30, 1.20), .26), .012, FC_LEATH)
    for sg in (-1, 1):
        with put(mb, .52+sg*.065, .27, .90, 0, 90), tint(mb, '#3A342C'): lathe(mb, [(0, -.12, .7), (.050, -.115, 1), (.042, .09, 1.2), (.058, .10, 1), (0, .11, .6)], PLASTER, n=L3(10, 8, 6))
    pelt(mb, R, lambda u, v: Vector((lerp(.05, .25, u), .33-.03*math.sin(u*9)*(1-v), 1.24-(1-v)*(.55+.1*math.sin(u*11)))), DEEP, k=5, h=.08)
    return mb, [((-2.0, .45, 0), (2.0, 1.1, 1.0), 'rot', 0), ((1.5, -.9, 0), (2.1, .45, .75), 'rot', 0)]
def floe_spear_bundle(R):
    """Fascio di lance e pertiche appoggiate tra loro, piantate nella neve e legate, con un laccio blu."""
    mb = MB()
    for i, (bx, by, kind) in enumerate(((-.42, -.20, 'ice'), (.40, -.24, 'bone'), (.34, .30, 'core'), (-.36, .28, None), (.02, -.38, None))):
        a = Vector((bx, by, -.05)); j = Vector((R.uniform(-.04, .04), R.uniform(-.04, .04), 1.20)); b = a+(j-a)*(1.55+.05*(i % 3))
        woody(mb, R, [a, a.lerp(b, .5), b], .034, .028, R.choice(FC_WOOD), n=8, tip=False)
        if kind:
            d = (b-a).normalized()
            with put(mb, b.x, b.y, b.z-.04, math.degrees(math.atan2(d.y, d.x)), 0, math.degrees(math.acos(d.z))): head(mb, R, 0, kind)
            fl_lash(mb, b-d*.10, d, .042, 6, .011, FC_HEMP)
    for k in range(4): fc_ring(mb, (0, 0, 1.14+.035*k), (1, 0, 0), (0, 1, .1*(k-1.5)), .12, .12, .018, FC_HEMP)
    fl_tassel(mb, R, (.08, -.13, 1.16), .50)
    fc_snow(mb, R, [(0, 0, .55, .45, .12)])
    return mb, [((-.4, -.35, 0), (.4, .3, 1.5), 'rot', 0)]
def fc_barrel(mb, R, x, y, z, r, h):
    with tint(mb, '#7A5636'): lathe(mb, [(r*.82, 0, .7), (r, h*.3, 1), (r*1.04, h*.5, 1.1), (r, h*.7, 1), (r*.82, h, .9), (r*.72, h, .6), (0, h*.95, .8)], PLASTER, (x, y, z), n=L3(16, 11, 8))
    for k, q in ((.12, .90), (.34, 1.02), (.68, 1.02), (.88, .90)): fc_ring(mb, (x, y, z+h*k), (1, 0, 0), (0, 1, 0), r*q*1.01, r*q*1.01, .016, '#3A342C')
    if C.lod == 0:
        for i in range(12):
            d = polar(1, 30*i); cord(mb, [Vector((x, y, z+h*k))+d*r*q for k, q in ((.02, .83), (.3, 1.005), (.5, 1.045), (.7, 1.005), (.98, .83))], .004, '#4A3422')
def fc_crate(mb, R, x, y, z, w, d, h, rz=0):
    with put(mb, x, y, z, rz):
        with tint(mb, WOOD_B[2]): plank(mb, R, (0, 0, h*.5), (w-.05, d-.05, h-.02), long=0)
        for zz in (.035, h-.035):
            for sg in (-1, 1):
                with tint(mb, WOOD_D): plank(mb, R, (0, sg*(d*.5-.02), zz), (w, .045, .07), long=0)
                with tint(mb, WOOD_D): plank(mb, R, (sg*(w*.5-.02), 0, zz), (.045, d-.08, .07), long=1)
        for sx in (-1, 1):
            for sy in (-1, 1): woody(mb, R, [(sx*(w*.5-.01), sy*(d*.5-.01), 0), (sx*(w*.5-.01), sy*(d*.5-.01), h)], .034, .034, '#5E4230', n=7, tip=False)
def floe_barrel_nook(R):
    """Angolo delle scorte: casse, barile, fagotti di pelliccia, secchiello, faretra di aste e lanterna accesa."""
    mb = MB()
    fc_crate(mb, R, -.72, .12, 0, .74, .56, .42, 6); fl_cushion(mb, R, (-.72, .12, .60), .70, .50, .36, '#8A6A4C', 320)
    for x in (-.90, -.55): fc_ring(mb, (x, .12, .60), (0, 1, 0), (0, 0, 1), .255, .185, .016, FC_HEMP, .7)
    fc_crate(mb, R, .42, .34, 0, .62, .52, .66, -8); fc_lamp(mb, R, (.46, .30, .665), 1.3)
    fc_barrel(mb, R, -.30, -.40, 0, .25, .58)
    fl_cushion(mb, R, (.24, -.30, .20), .60, .48, .42, '#A89A84', 320, 14); fc_ring(mb, (.24, -.30, .20), polar(1, 104), (0, 0, 1), .245, .215, .016, FC_HEMP, .7)
    with tint(mb, '#6E5236'): lathe(mb, [(.11, 0, .7), (.14, .24, 1), (.11, .24, .5), (0, .20, .4)], PLASTER, (.70, -.16, 0), n=L3(12, 9, 6))
    fc_ring(mb, (.70, -.16, .25), (1, 0, 0), (0, 0, 1), .14, .14, .010, FC_LEATH)
    for i in range(5):
        a = Vector((-.10+.05*i, .42, .02)); b = a+Vector((-.34+.05*i, .10, 1.15+.06*(i % 2))); woody(mb, R, [a, b], .020, .018, R.choice(FC_WOOD), n=7, tip=False)
        with put(mb, b.x, b.y, b.z-.02, 0, 0, -16, .45): head(mb, R, 0, 'ice' if i % 2 else 'bone')
    fc_snow(mb, R, [(-1.10, .20, .28, .3, .12), (.82, .40, .28, .24, .14)])
    return mb, [((-1.1, -.55, 0), (.85, .6, .72), 'rot', 0)]
def floe_log_seat(R):
    """Tronco da seduta, 2,2 m, con pelliccia, tazza, matassa e due pile di sassi."""
    mb = MB()
    woody(mb, R, [(-1.10, 0, .24), (0, .03, .23), (1.10, -.02, .26)], .19, .16, '#8A7A68', n=14, groove=.22, frost=.2, tip=False)
    for x in (-.70, .70): stone_(mb, R, (x, 0, .05), (.34, .46, .18), R.uniform(-20, 20), '#7C8898')
    pelt(mb, R, lambda u, v: (lambda a: Vector((lerp(.05, .72, u)+.06*math.sin(v*8), math.cos(a)*(.215+.04*math.sin(u*7)), .245+math.sin(a)*.205-.06*(v > .9))))(lerp(-.35, 3.7, v)), '#A8855E', k=9, h=.11)
    cup(mb, R, -.34, -.02, .41, '#8A6A46', 1.4)
    for x, y, n in ((-.95, -.42, 4), (1.28, -.16, 3)):
        z = 0
        for i in range(n):
            w = .30-.055*i; stone_(mb, R, (x, y, z+.05), (w, w*.85, .11), R.uniform(0, 180), R.choice(('#6E7A8C', '#7C8898'))); z += .09
    fc_coil(mb, R, .10, -.46, .015, .19, 4, t=.022)
    fc_snow(mb, R, [(-.55, .22, .45, .22, .13)])
    return mb, [((-1.15, -.2, 0), (1.15, .22, .45), 'rot', 0)]
def floe_rope_post(R):
    """Palo biforcuto sbiancato, 1,6 m, con una matassa di corda appesa, straccio blu e legature."""
    mb = MB()
    fl_branch(mb, R, [(0, 0, -.08), (.05, 0, .60), (-.02, 0, 1.15), (-.10, 0, 1.62)], .14, .065, '#C8BCA4')
    fl_branch(mb, R, [(0, 0, .98), (-.24, 0, 1.22), (-.40, 0, 1.44)], .070, .040, '#C8BCA4')
    for z, r in ((1.02, .115), (1.22, .10)): fl_lash(mb, (0, 0, z), (0, 0, 1), r, 7, .020, FC_HEMP)
    cord(mb, [Vector((-.33, -.04, 1.36)), Vector((-.34, -.08, .98))], .018, FC_HEMP)
    for k in range(4): fc_ring(mb, (-.34+.012*k, -.08-.018*k, .76+.015*k), (1, 0, .05*(k-1)), (0, 0, 1), .11+.012*k, .23-.015*k, .018, FC_HEMP, .8)
    fl_lash(mb, (-.33, -.11, .97), (0, 0, 1), .05, 5, .012, FC_LEATH)
    pelt(mb, R, lambda u, v: Vector((lerp(.02, .30, u)+.03*(1-v)*math.sin(u*5), -.12-.05*math.sin(u*9)*(1-v), 1.18-(1-v)*(.62+.14*math.sin(u*13)))), DEEP, k=6, h=.10)
    fc_snow(mb, R, [(0, 0, .34, .30, .12)])
    return mb, [((-.16, -.16, 0), (.16, .16, 1.5), 'rot', 0)]
def floe_strap_rail(R):
    """Stenditoio delle cinghie, 2,8 m: due ritti e una traversa con finimenti, corde, pelli, un telo blu e la lanterna."""
    mb = MB()
    for x in (-1.20, 1.20):
        fl_branch(mb, R, [(x, 0, -.08), (x+.05, 0, 1.0), (x-.02, 0, 2.05)], .085, .06, '#8A7A68')
        for sg in (-1, 1): fl_branch(mb, R, [(x+sg*.34, 0, 0), (x+.02, 0, .55)], .045, .035, '#8A7A68')
        fl_lash(mb, (x, 0, 1.84), (0, 0, 1), .09, 7, .020, FC_HEMP)
    fl_branch(mb, R, [(-1.48, -.05, 1.83), (0, -.06, 1.81), (1.52, -.05, 1.86)], .055, .050, '#A8987C')
    for x, n, col, l in ((-1.00, 4, FC_LEATH, 1.30), (-.74, 3, '#3A2A22', 1.05), (.56, 3, FC_HEMP, 1.20), (.78, 3, '#3A2A22', .95)):
        for k in range(n):
            fc_ring(mb, (x+.035*k, -.07-.014*k, 1.84-l*(1-.12*k)*.5), (1, 0, .06*(k-1)), (0, 0, 1), .06+.012*k, l*(1-.12*k)*.5, .018, col, .75)
    for x, w, h, col in ((-.34, .50, 1.05, '#8A6E54'), (.18, .34, .95, DEEP)):
        pelt(mb, R, lambda u, v: Vector((x+(u-.5)*w*(.8+.3*(1-v)), -.12-.04*math.sin(u*8)*(1-v), 1.84-(1-v)*h*(1-.14*abs(u-.5)*2))), col, k=6, h=.13)
    cord(mb, [Vector((1.05, -.06, 1.82)), Vector((1.05, -.12, 1.58))], .010, '#34302C'); fc_lamp(mb, R, (1.05, -.12, 1.27))
    fc_snow(mb, R, [(-1.2, 0, .34, .26, .11), (1.2, 0, .34, .26, .11)])
    return mb, [((-1.3, -.12, 0), (-1.1, .12, 2.0), 'rot', 0), ((1.1, -.12, 0), (1.3, .12, 2.0), 'rot', 0), ((-1.1, -.14, .6), (1.1, .08, 1.9), 'rot', 0)]
def floe_summit_beacon(R):
    """Faro di vetta: cumulo di pietre scure, conca col fuoco, tre zanne, due aste con le bandiere blu strappate (4 m)."""
    mb = MB()
    for i, (r, n) in enumerate(((.74, 12), (.64, 11), (.56, 10), (.48, 9), (.42, 8))):
        for k in range(n):
            a = 360*(k+.5*(i % 2))/n; p = polar(r, a, .12+.20*i)
            stone_(mb, R, tuple(p), (6.6*r/n, .34, .24), a+90, R.choice(('#4C505C', '#5A5E6A', '#424650')))
    stone_(mb, R, (0, 0, .62), (.66, .66, 1.0), 0, '#3A3E48')
    with tint(mb, '#2E2A28'): lathe(mb, [(.20, 1.10, .7), (.30, 1.13, 1), (.50, 1.34, 1.1), (.52, 1.42, .9), (.44, 1.42, .6), (0, 1.30, .4)], PLASTER, n=L3(20, 13, 8))
    fc_ring(mb, (0, 0, 1.38), (1, 0, 0), (0, 1, 0), .52, .52, .025, '#6A5A48')
    for x, y in ((-.14, .05), (.14, -.04), (0, .12)): fl_flame(mb, R, x, y, 1.32, .55)
    for a in (210, 270, 330):
        P = [polar(q, a, z) for q, z in ((.62, .80), (.76, 1.18), (.72, 1.52), (.58, 1.80))]
        painted(mb, M_BONE, lambda: bone(mb, R, P, (.090, .070, .045, .010), TUSK, seg=4)); fl_lash(mb, P[1], (0, 0, 1), .085, 5, .018, FC_HEMP)
    for x, h, w in ((-.62, 4.0, .95), (.62, 3.6, .75)):
        fl_branch(mb, R, [(x, .28, .1), (x*1.04, .28, h*.55), (x*.98, .28, h-.35)], .065, .045, '#C8BCA4')
        blade_flat_pts = [(x*.98-.05, h-.38), (x*.98, h), (x*.98+.05, h-.38)]
        with put(mb, 0, .28, 0): blade_flat(mb, R, blade_flat_pts, .025, '#E6DCC4', M_BONE)
        top = h-.45; f = lambda u, v: Vector((x*.98-u*w, .28+.10*math.sin(u*8)*u, top-u*.35-(1-v)*(.80-.35*u)-.10*u*math.sin(v*16)*(1 if u > .7 else 0)))
        pelt(mb, R, f, DEEP, k=8, h=.06)
        cord(mb, [f(.18+.6*i/10, .55+.14*math.sin(i*.9))+Vector((0, -.03, 0)) for i in range(11)], .022, '#C8D4E0')
        fl_tassel(mb, R, (x*.98+.06, .24, top), .60)
    fc_snow(mb, R, [(-.75, .25, .35, .3, .14), (.70, -.20, .30, .28, .12)])
    return mb, [((-.8, -.8, 0), (.8, .8, 1.4), 'rot', 0)]
FLOE_CORNERS = {n_: no_skirt(f_) for n_, f_ in (("floe_harpoon_float", floe_harpoon_float), ("floe_fishing_set", floe_fishing_set), ("floe_scraper_frame", floe_scraper_frame), ("floe_anchor", floe_anchor), ("floe_harness", floe_harness), ("floe_snowshoes", floe_snowshoes), ("floe_bow_drill", floe_bow_drill), ("floe_needle_kit", floe_needle_kit), ("floe_snow_goggles", floe_snow_goggles), ("floe_knives", floe_knives), ("floe_sled_berth", floe_sled_berth), ("floe_snow_nook", floe_snow_nook), ("floe_spear_bundle", floe_spear_bundle), ("floe_barrel_nook", floe_barrel_nook), ("floe_log_seat", floe_log_seat), ("floe_rope_post", floe_rope_post), ("floe_strap_rail", floe_strap_rail), ("floe_summit_beacon", floe_summit_beacon))}
