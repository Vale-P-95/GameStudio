"""Gola delle Eight Vales (tavola 04-eight-vales-bambu): la roccia dietro le due cascate.

L'acqua ha scavato la parete: la rupe rientra in alto sotto il labbro e sporge al piede, dove i massi caduti rompono il getto.
Senza questi pezzi si vede il terreno a gradoni beige. Origine al piede, sotto il labbro; l'acqua cade verso -Y (davanti)."""


def _gola_wall(seed, high, half, foot, top):
    """`high` altezza del labbro, `half` mezza larghezza, `foot` e `top` quanto la roccia sporge davanti al labbro (m)."""
    def go(_):
        mb = MB(); S, R = el_rng(f'mountain_fall_wall_{seed}'); d = 3.2; es_anchor(mb, R, (0, .6, 0))
        at = lambda z, front, w: (z, 0, d*.90-front, w, d)
        _erem_crag(mb, S, [at(-1.6, foot+.9, half+1.5), at(.6, foot+.4, half+1.2), at(high*.28, lerp(foot, top, .42), half+.7), at(high*.62, lerp(foot, top, .78), half+.5), at(high-.55, top, half+.35)], seed*1.7, 64, int(high*3.4), top=False, moss=.55)
        for sg in (-1, 1):                                                                 # spalle: due quinte che chiudono contro la gola
            _erem_crag(mb, S, [(-1.4, sg*(half+1.5), 1.2-foot, 1.5, 2.0), (high*.45, sg*(half+1.35), 1.9-foot*.5, 1.15, 1.7), (high*.92, sg*(half+1.2), 2.3, .95, 1.5)], seed+sg*2.3, 22, int(high*1.6), moss=.45)
        for i in range(9):                                                                 # massi al piede, piu' fitti ai lati del getto
            sg = 1 if i % 2 else -1; x = sg*S.uniform(half*.55, half+1.8); r = S.uniform(.45, 1.05)
            el_rock(mb, S, (x, -foot-S.uniform(.2, 1.3), -.05), (r, r*.85, r*.8), S.uniform(0, 180), moss=.5)
        for i in range(12):
            sg = 1 if i % 2 else -1; z = high*S.uniform(.12, .95); el_bush(mb, R, (sg*(half+S.uniform(.7, 1.6)), -lerp(foot, top, z/high)-.1, z), S.uniform(.5, .85), 60)
        return mb, [((-half-1, -foot*.5, -1.5), (half+1, 3, high-1))]
    return go


LATE.update(mountain_fall_wall_high=_gola_wall(3, 17.9, 2.3, 2.7, .30), mountain_fall_wall_low=_gola_wall(5, 7.8, 2.8, 1.75, .30)); BARE.update(('mountain_fall_wall_high', 'mountain_fall_wall_low'))
