# ---------- Scrivenhold, la strada a scalini sotto l'acquedotto (tavola 207): grande arco di calcare che scavalca il viale, e le mescite con le tende rosse.
# Usa il calcare di archive.py (lbox, lface, lwall, lcourse, pinnacle) e lanterne e stendardi di chancery.py.
AQ_Y = 1.25                                                                   # mezzo spessore dell'acquedotto
AQ_ARCHES = ((0.0, 6.9, 8.0), (-11.7, 3.2, 8.0), (10.0, 1.5, 8.0))            # (centro, mezza luce, imposta); x locale, 0 = asse della scalea
AQ_PIERS = ((-15.7, .8), (-7.7, .8), (7.7, .8), (12.3, .8))                   # (centro, mezza larghezza)
AQ_X0, AQ_X1, AQ_TOP = -16.5, 13.1, 16.6

def aqueduct(R):
    """Acquedotto di 30 m: tre archi a tutto sesto su quattro pile, ghiere di conci, cornicione, parapetto di ferro, stendardi e lanterne sulle pile."""
    mb = MB()
    for side in (-1, 1):                                                       # le due fronti
        with put(mb, 0, side*AQ_Y, 0, 0 if side < 0 else 180):
            m_ = 1 if side < 0 else -1
            lwall(mb, min(m_*AQ_X0, m_*AQ_X1), max(m_*AQ_X0, m_*AQ_X1), -.3, AQ_TOP, [(m_*cx, hw, [(-.3, zs)]) for cx, hw, zs in AQ_ARCHES], 1. if side < 0 else .9)
            for cx, hw, zs in AQ_ARCHES:                                      # ghiera a conci e rilievo esterno
                m = max(7, round(hw*L3(4.4, 3.0, 1.8))) | 1; ring = .62 if hw > 4 else .42
                for i in range(m):
                    a = math.pi*(i+.5)/m; w = 2*(hw+ring*.5)*math.tan(math.pi/2/m); key = i == m//2
                    with put(mb, m_*cx-hw*math.cos(a), 0, zs+hw*math.sin(a), 0, 0, math.degrees(a)-90): lbox(mb, -w/2+.012, w/2-.012, -.14-(.08 if key else 0), .02, 0, ring+(.18 if key else 0), 1.08+.10*(i % 2))
            for px, ph in AQ_PIERS:
                x = m_*px
                lbox(mb, x-ph-.22, x+ph+.22, -.34, .02, -.3, 1.1, .96); lbox(mb, x-ph-.14, x+ph+.14, -.26, .02, 7.55, 8.0, 1.18)
                lbox(mb, x-ph+.1, x+ph-.1, -.20, .02, 8.0, 15.4, 1.04); lbox(mb, x-ph-.08, x+ph+.08, -.30, .02, 15.0, 15.4, 1.16)
                if side < 0: wall_lamp(mb, R, x, 3.4, -.22)
                if abs(px) < 8: wall_banner(mb, R, x, 13.6 if side < 0 else 13.0, 4.6, 1.1, -.55)
            lcourse(mb, min(m_*AQ_X0, m_*AQ_X1), max(m_*AQ_X0, m_*AQ_X1), 15.4, ((.22, .16), (.20, .36), (.30, .52)))
            lbox(mb, min(m_*AQ_X0, m_*AQ_X1), max(m_*AQ_X0, m_*AQ_X1), -.30, -.02, AQ_TOP-.05, AQ_TOP+.55, 1.04)
    for cx, hw, zs in AQ_ARCHES:                                               # intradosso e spalle degli archi
        n = L3(24, 14, 8); P_ = [(cx-hw, -.3)]+[(cx-hw*math.cos(math.pi*i/n), zs+hw*math.sin(math.pi*i/n)) for i in range(n+1)]+[(cx+hw, -.3)]
        for i, ((xa, za), (xb, zb)) in enumerate(zip(P_, P_[1:])):
            lface(mb, [(xa, -AQ_Y, za), (xa, AQ_Y, za), (xb, AQ_Y, zb), (xb, -AQ_Y, zb)], .66+.06*(i % 2), 'yz' if abs(xa-xb) < abs(za-zb) else 'xy')
    for x, k in ((AQ_X0, -1), (AQ_X1, 1)):                                     # testate
        f = [(x, -AQ_Y, -.3), (x, AQ_Y, -.3), (x, AQ_Y, AQ_TOP), (x, -AQ_Y, AQ_TOP)]; lface(mb, f if k > 0 else f[::-1], .85, 'yz')
    lface(mb, [(AQ_X0, -AQ_Y, AQ_TOP), (AQ_X1, -AQ_Y, AQ_TOP), (AQ_X1, AQ_Y, AQ_TOP), (AQ_X0, AQ_Y, AQ_TOP)], .7, 'xy')
    for side in (-1, 1):
        iron_rail(mb, R, (AQ_X0, side*(AQ_Y+.12), AQ_TOP+.55), (AQ_X1, side*(AQ_Y+.12), AQ_TOP+.55), .9)
    for px, ph in AQ_PIERS: pinnacle(mb, px, -AQ_Y-.1, AQ_TOP+.55, .8); pinnacle(mb, px, AQ_Y+.1, AQ_TOP+.55, .8)
    tufts_at(mb, R, -7.9, -7.5, -.1, .1, .3, 1)
    return mb, [((px-ph, -AQ_Y, -.3), (px+ph, AQ_Y, 8.0)) for px, ph in AQ_PIERS]

def tavern(kind):
    def go(R):
        """Mescita addossata al muro (y = 0): tenda rossa a festoni su due pali, tavolo, sgabelli, botti, casse e lanterna accesa. 3,6 m di fronte."""
        mb = MB(); W = 1.8; D = 1.65
        def awn(u, v): return Vector((lerp(-W, W, u), -D*v-.04, 3.05-.62*v-.07*math.sin(math.pi*((u*5) % 1))*v*v))
        for s_ in (1, -1):
            with tint(mb, AWAX): sheet(mb, lambda u, v: awn(u, v)+Vector((0, 0, .006*s_)), L3(30, 15, 5), L3(6, 3, 2), PLASTER, lambda u, v: .72+.30*math.sin(u*31)**2*.5+.14*v, flip=s_ > 0)
        with tint(mb, '#C9A050'): [rod(mb, R, awn(i/15, 1.0), awn((i+1)/15, 1.0), .012) for i in range(15)]
        with tint(mb, HWD):
            for sg in (-1, 1): rod(mb, R, (sg*(W-.06), -D, 0), (sg*(W-.06), -D, 2.45), .045)
            rod(mb, R, (-W, -D-.02, 2.43), (W, -D-.02, 2.43), .035)
        tx = -.55 if kind == 'a' else .45
        with tint(mb, '#7A5236'):
            cut_box(mb, tx-.62, tx+.62, -1.30, -.60, .72, .08, 1.0)
            for sx in (-.52, .52):
                for sy in (-1.20, -.70): cut_box(mb, tx+sx-.05, tx+sx+.05, sy-.05, sy+.05, 0, .72, .85)
            for x, y in ((tx-.95, -1.0), (tx+.95, -.85), (tx+.1, -1.65)):
                cut_box(mb, x-.19, x+.19, y-.19, y+.19, .42, .07, 1.05); [rod(mb, R, (x+a, y+b, 0), (x+a*.6, y+b*.6, .43), .028) for a in (-.16, .16) for b in (-.16, .16)]
        for x, y, z, ck in ((W-.45 if kind == 'a' else -W+.45, -.45, 0, 1), (W-.95 if kind == 'a' else -W+.95, -.35, 0, 1), (W-.68 if kind == 'a' else -W+.68, -.42, .92, .8)):
            with put(mb, x, y, z, s=ck):
                with tint(mb, '#8A5A38'): lathe(mb, [(.26, 0, .7), (.32, .24, 1), (.34, .46, 1.05), (.32, .68, 1), (.26, .92, .9), (0, .92, .8)], PLASTER, n=L3(18, 10, 6))
                with tint(mb, KIRON): [lathe(mb, [(r_, h_, .8), (r_+.012, h_+.03, 1.1), (r_, h_+.06, .8)], IRON, n=L3(18, 10, 6)) for r_, h_ in ((.285, .12), (.33, .60), (.28, .80))]
        for x, z in ((tx-.2, .80), (tx+.28, .80)):
            with put(mb, x, -.95, z), tint(mb, '#B5793F'): lathe(mb, [(.05, 0, .8), (.065, .06, 1.1), (.055, .14, 1), (0, .14, .7)], PLASTER, n=L3(12, 8, 5))
        wall_lamp(mb, R, -W+.2 if kind == 'a' else W-.2, 2.0, -.02)
        hidden_tuft(mb, R, 0, .5)
        sg = 1 if kind == 'a' else -1
        return mb, [((tx-.66, -1.34, 0), (tx+.66, -.56, .8)), ((min(sg*(W-1.25), sg*(W-.1)), -.75, 0), (max(sg*(W-1.25), sg*(W-.1)), -.05, 1.0))]
    return go

AQUEDUCT207 = {"hold_aqueduct": aqueduct, "hold_tavern_a": tavern('a'), "hold_tavern_b": tavern('b')}
