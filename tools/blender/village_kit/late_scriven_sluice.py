# ---------- Scrivenhold: casa della chiusa in fondo al viale. Il canale del primo tratto finisce sotto l'arco di canal_mouth (city.py), che era solo una facciata:
# dalla strada a sud se ne vedeva il retro vuoto. Qui l'arco e' il fronte di una casetta di conci, dove il custode apre e chiude l'acqua.
def sluice_house(R):
    """Casa della chiusa, 5,3 x 3,2 m, fronte sull'acqua a y = 0 verso -Y: arco con inferriata e stendardi, fianchi con la finestra della stanza sopra la volta, porta del custode sul retro, terrazza di lastre con balaustra."""
    H = 4.8; X, Y = 2.62, 3.2; mb, _ = canal_mouth(H)(R); TOWN_SALT[0] = 71; TOWN_WOOD[0] = '#5A4636'
    walls = ((X, .06, 90, Y-.06), (X, Y, 180, 2*X), (-X, Y, -90, Y-.06))                           # destra, retro, sinistra
    for k, (x, y, rz, w) in enumerate(walls):
        with put(mb, x, y, 0, rz):
            if k == 1:
                cut_wall(mb, R, lambda p, q: [(0, w)], -.6, H-.2, .06, .44, (.8, 1.3), .035)
                town_door(mb, R, w*.5, 1.0, 2.05, 1, '#4A5648'); town_win(mb, R, 1.02, 3.05, .62, .95, True, grate=True); town_win(mb, R, w-1.02, 3.05, .62, .95, False, grate=True)
                with put(mb, w*.5+1.05, -.22, 2.05): lantern_box(mb, R, .09, .13, .28)
                with tint(mb, KIRON): rod(mb, R, (w*.5+1.05, .02, 2.52), (w*.5+1.05, -.24, 2.52), .02)
            else:
                cut_wall(mb, R, lambda p, q: [(0, w)], -CD, H-.2, .06, .44, (.8, 1.3), .035); town_win(mb, R, w*.5, 2.75, .74, 1.15, k == 0)
            with tint(mb, HS3): cut_box(mb, -.02, w+.02, -.12, .02, .34, .74, 1., .04)                # zoccolo
            cornice(mb, 0, w, H-.30, ((.10, .13), (.12, .24)))
        with put(mb, x, y, H-.06, rz), put(mb, 0, .14, 0): balustrade(mb, R, .12, w-.12, 0, (k == 1, k == 1))
    for i in range(L3(4, 3, 2)):                                                                    # lastre della terrazza, in pendenza verso il canale
        n = L3(4, 3, 2)
        for j in range(3): lbox(mb, lerp(-X, X, i/n)+.006, lerp(-X, X, (i+1)/n)-.006, lerp(.0, Y, j/3)+.006, lerp(.0, Y, (j+1)/3)-.006, H-.24, H-.04+.02*j, .84+.07*((i*3+j) % 4))
    tufts_at(mb, R, -X, -1.0, Y+.06, Y+.25, 0, L3(4, 2, 1)); tufts_at(mb, R, 1.0, X, Y+.06, Y+.25, 0, L3(4, 2, 1)); TOWN_SALT[0] = 0; TOWN_WOOD[0] = '#6B4E38'
    return mb, [((-X, -.12, -CD), (-1.6, Y+.05, H)), ((1.6, -.12, -CD), (X, Y+.05, H)), ((-1.6, -.12, -.6), (1.6, Y+.05, H)), ((-X, -.12, H), (X, .35, H+1.05)), ((-X, Y-.35, H), (X, Y+.05, H+1.05)), ((-X, .35, H), (-X+.35, Y-.35, H+1.05)), ((X-.35, .35, H), (X, Y-.35, H+1.05))]


LATE["hold_sluice_house"] = sluice_house
