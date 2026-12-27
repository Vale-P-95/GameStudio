# ---------- Cedar Deep, villaggio sulle funi (tavole dell'estensione, 24/12): il ponte di corda spezzato
def forest_rope_bridge_broken(R):
    """Ponte crollato: parte da x = 0 (bordo della passerella) e finisce nel vuoto a 6 m. Si cammina sui primi 3,6 m,
    oltre le assi pendono e si cade. Corde strappate che ciondolano, pali e nodi come il ponte intero."""
    mb = MB(); S, W, hold = 6.0, 1.4, 3.6
    z = lambda x: -1.5*(max(0, x)/S)**2.2
    n = L3(20, 13, 6)
    for i in range(n):
        x = S*(i+.5)/n
        if x > hold and (i % 3 == 1): continue                                        # assi mancanti verso la rottura
        sl = math.atan2(z(x+.1)-z(x-.1), .2); torn = max(0, x-hold)/(S-hold)
        with tint(mb, R.choice((DECK_, '#B8926A', '#97734E', '#A47C50'))):
            plank(mb, R, (x, R.gauss(0, .03+.12*torn), z(x)-.035), (S/n*.86, W*R.uniform(.94, 1.08)*(1-.35*torn*R.random()), .065),
                  Matrix.Rotation(-sl, 4, 'Y') @ Matrix.Rotation(R.gauss(0, .04+.25*torn), 4, 'Z') @ Matrix.Rotation(R.gauss(0, .35*torn), 4, 'X'), long=1)
    k = L3(18, 10, 5)
    for y in (-W*.36, W*.36):
        cord(mb, [Vector((S*.93*i/k, y, z(S*.93*i/k)-.10)) for i in range(k+1)], .045)
        end = Vector((S*.93, y, z(S*.93)-.10)); cord(mb, [end, end+Vector((.18, y*.25, -.6)), end+Vector((.10, y*.35, -1.5-R.random()*.5))], .032)
    for sg in (-1, 1):
        y = sg*(W/2+.20); log(mb, R, (-.05, y, -1.0), (.02, y, 1.55), .17, .14, wob=.16); wrap(mb, -.02, y, .90, .185, 6); wrap(mb, -.02, y, -.12, .185, 4)
        top = [Vector((x, sg*(W/2+.20-.08*x/S), .97+z(x)-.05*x)) for x in (0, 1.0, 2.0, 3.0, 3.6)]
        cord(mb, top, .040)
        a = top[-1]; cord(mb, [a, a+Vector((.45, sg*.10, -.55)), a+Vector((.55, sg*.14, -1.45-R.random()*.6))], .032)   # corrimano strappato
        for x in (1.2, 2.4, 3.4):
            a = Vector((x, sg*(W/2+.20-.08*x/S), .97+z(x)-.05*x)); b = Vector((x, sg*W*.40, z(x)-.09)); cord(mb, [a, a.lerp(b, .5)+Vector((0, sg*.04, 0)), b], .020)
    moss_run(mb, R, lambda t: Vector((.05, lerp(-W/2-.3, W/2+.3, t), -.04)), 6, (.05, .12))
    log(mb, R, (.02, -W/2-.36, -.16), (.02, W/2+.36, -.16), .13, wob=.12)
    q = 6
    return mb, [((hold*i/q, -W/2, z(hold*i/q)-.25), (hold*(i+1)/q, W/2, 0), z(hold*i/q), z(hold*(i+1)/q), 'x') for i in range(q)]
ROPES = {"forest_rope_bridge_broken": forest_rope_bridge_broken}
