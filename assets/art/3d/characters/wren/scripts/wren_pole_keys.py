"""Two-handed pole clips for wren_blade_combat.py.

Body frame as there (x = Wren's left, y = up, z = forward); hands are relative
to the chest, `blade` is where the pole's head points and `lshaft` is how far up
the shaft from the right hand the left one holds. Every clip is stretched by the
game to the length of the move that plays it (player_animator.play_one_shot), so
the blow lands between 18 and 34 per cent of the clip, where the pole moves of
src/resources/weapons/moves open their hit window."""

_STANCE = dict(
    hip=(0.0, -0.075, 0.0), yaw=-28.0, twist=-6.0, lean=8.0,
    rh=(-0.19, -0.17, 0.08), blade=(0.34, 0.34, 0.87), lshaft=0.40,
    lf=(0.13, 0.09, 0.19), rf=(-0.17, 0.09, -0.17), lfy=14.0, rfy=-40.0,
    lfp=0.0, rfp=0.0, ext=0.0, aim=(0.0, 0.0, 1.0), lh=(0.0, 0.0, 0.0),
    rhx=-0.9, rhy=-0.6, rhz=-0.5, lhx=0.8, lhy=-0.8, lhz=-0.2,
)


def _key(**changes):
    out = dict(_STANCE)
    out.update(changes)
    return out


# Coil on the back leg, then the back hip drives the point out with a short step.
THRUST = [
    (0.0, _STANCE),
    (0.07, _key(hip=(-0.02, -0.13, -0.10), yaw=-48.0, twist=-18.0, lean=4.0,
                rh=(-0.24, -0.13, -0.12), blade=(0.14, 0.08, 0.99), lshaft=0.36,
                lf=(0.13, 0.14, 0.22), lfp=12.0)),
    (0.17, _key(hip=(0.02, -0.17, 0.17), yaw=6.0, twist=16.0, lean=22.0,
                rh=(-0.05, -0.07, 0.38), blade=(0.04, 0.02, 1.0), lshaft=0.22,
                lf=(0.13, 0.09, 0.44), rfy=-22.0, rfp=18.0)),
    (0.24, _key(hip=(0.02, -0.18, 0.19), yaw=10.0, twist=18.0, lean=24.0,
                rh=(-0.04, -0.08, 0.41), blade=(0.03, -0.02, 1.0), lshaft=0.21,
                lf=(0.13, 0.09, 0.44), rfy=-20.0, rfp=22.0)),
    (0.38, _key(hip=(0.0, -0.11, 0.06), yaw=-18.0, twist=-2.0, lean=13.0,
                rh=(-0.15, -0.15, 0.15), blade=(0.22, 0.22, 0.95), lshaft=0.36,
                lf=(0.13, 0.12, 0.30), lfp=8.0)),
    (0.55, _STANCE),
]

# A level sweep from the right: hips first, chest after, the pole last.
SPIN = [
    (0.0, _STANCE),
    (0.11, _key(hip=(-0.05, -0.13, -0.05), yaw=-46.0, twist=-26.0, lean=12.0,
                rh=(-0.24, -0.10, -0.04), blade=(-0.92, 0.22, 0.32), lshaft=0.22)),
    (0.20, _key(hip=(0.0, -0.17, 0.06), yaw=-4.0, twist=-14.0, lean=16.0,
                rh=(-0.17, -0.10, 0.24), blade=(-0.45, 0.02, 0.89), lshaft=0.28,
                lf=(0.17, 0.09, 0.32))),
    (0.29, _key(hip=(0.04, -0.18, 0.09), yaw=24.0, twist=12.0, lean=18.0,
                rh=(0.0, -0.09, 0.27), blade=(0.75, 0.0, 0.66), lshaft=0.30,
                lf=(0.17, 0.09, 0.32), rfy=-18.0, rfp=18.0)),
    (0.40, _key(hip=(0.06, -0.15, 0.05), yaw=40.0, twist=24.0, lean=15.0,
                rh=(0.09, -0.08, 0.18), blade=(0.97, 0.10, -0.22), lshaft=0.24,
                lf=(0.17, 0.09, 0.32), rfy=-10.0, rfp=24.0, rhy=-1.1, rhz=-0.1)),
    (0.55, _key(hip=(0.03, -0.11, 0.02), yaw=18.0, twist=8.0, lean=12.0,
                rh=(-0.05, -0.14, 0.18), blade=(0.70, 0.28, 0.66), lshaft=0.34,
                rfy=-24.0, rfp=8.0)),
    (0.78, _STANCE),
]

# Overhead: rise on the toes, hang an instant, drop the whole body behind the head.
SLAM = [
    (0.0, _STANCE),
    (0.10, _key(hip=(0.0, -0.04, -0.05), yaw=-16.0, lean=-4.0,
                rh=(-0.17, 0.12, 0.06), blade=(0.12, 0.96, 0.24), lshaft=0.30,
                lf=(0.14, 0.16, 0.30), lfp=18.0, lhx=1.0, lhy=-0.3, lhz=0.2)),
    (0.18, _key(hip=(0.0, -0.02, -0.04), yaw=-10.0, lean=-12.0,
                rh=(-0.13, 0.27, 0.03), blade=(0.04, 0.95, -0.30), lshaft=0.28,
                lf=(0.14, 0.18, 0.36), lfp=22.0, rfp=14.0, rhx=-0.9, rhy=0.1, rhz=0.2, lhx=1.0, lhy=0.0, lhz=0.3)),
    (0.33, _key(hip=(0.0, -0.28, 0.12), yaw=-2.0, twist=4.0, lean=34.0,
                rh=(-0.09, -0.14, 0.28), blade=(0.02, -0.30, 0.95), lshaft=0.30,
                lf=(0.15, 0.09, 0.44), rfy=-28.0, rfp=20.0, lhx=0.9, lhy=-0.6, lhz=0.0)),
    (0.46, _key(hip=(0.0, -0.30, 0.13), yaw=-2.0, twist=4.0, lean=36.0,
                rh=(-0.09, -0.17, 0.27), blade=(0.02, -0.34, 0.94), lshaft=0.30,
                lf=(0.15, 0.09, 0.44), rfy=-28.0, rfp=18.0, lhx=0.9, lhy=-0.6, lhz=0.0)),
    (0.70, _key(hip=(0.0, -0.15, 0.06), yaw=-18.0, lean=16.0,
                rh=(-0.16, -0.17, 0.16), blade=(0.22, 0.12, 0.97), lshaft=0.38,
                lf=(0.14, 0.12, 0.34), lfp=8.0)),
    (0.98, _STANCE),
]

# Guard: the shaft slanted across the body, hands wide, weight settled. Loops.
_GUARD = _key(hip=(0.0, -0.11, -0.01), yaw=-18.0, twist=-4.0, lean=11.0,
              rh=(-0.20, -0.14, 0.22), blade=(0.62, 0.68, 0.39), lshaft=0.42,
              lf=(0.16, 0.09, 0.20), rf=(-0.19, 0.09, -0.18))


def _breath(a):
    return dict(_GUARD, hip=(0.0, -0.11 - 0.012 * a, -0.01), lean=11.0 + 1.6 * a,
                rh=(-0.20, -0.14 - 0.012 * a, 0.22))


GUARD = [(0.0, _breath(0.0)), (0.5, _breath(0.5)), (1.0, _breath(1.0)), (1.5, _breath(0.5)), (2.0, _breath(0.0))]


def _side_step(way):
    """A hop to Wren's left (`way` 1) or right (-1), in place: the game moves
    her. The far leg pushes, both feet leave the ground, the near foot lands
    first and the hips keep sinking after it."""
    lead, trail = ("lf", "rf") if way > 0 else ("rf", "lf")
    home = {"lf": (0.13, 0.09, 0.19), "rf": (-0.17, 0.09, -0.17)}

    def feet(lead_x, lead_y, trail_x, trail_y):
        a, b = home[lead], home[trail]
        return {lead: (a[0] + way * lead_x, lead_y, a[2]), trail: (b[0] + way * trail_x, trail_y, b[2])}

    return [
        (0.0, _STANCE),
        (0.06, _key(hip=(-0.07 * way, -0.17, 0.0), lean=12.0, blade=(0.45, 0.50, 0.74),
                    rh=(-0.18, -0.15, 0.12), **feet(0.04, 0.11, -0.03, 0.09))),
        (0.15, _key(hip=(0.07 * way, -0.05, 0.0), lean=6.0, twist=-6.0 - 10.0 * way,
                    blade=(0.45, 0.55, 0.70), rh=(-0.18, -0.13, 0.14), **feet(0.14, 0.24, 0.02, 0.19))),
        (0.25, _key(hip=(0.06 * way, -0.21, 0.0), lean=18.0, twist=-6.0 + 8.0 * way,
                    blade=(0.40, 0.42, 0.82), rh=(-0.18, -0.19, 0.14), **feet(0.10, 0.09, -0.02, 0.11))),
        (0.34, _key(hip=(0.02 * way, -0.14, 0.0), lean=14.0, **feet(0.03, 0.09, 0.0, 0.09))),
        (0.45, _STANCE),
    ]


# A backward spring: crouch, both feet off, land low with the point still ahead.
BACK_STEP = [
    (0.0, _STANCE),
    (0.055, _key(hip=(0.0, -0.20, 0.09), lean=20.0, rh=(-0.17, -0.17, 0.18), blade=(0.22, 0.22, 0.95))),
    (0.15, _key(hip=(0.0, -0.02, -0.13), lean=-8.0, rh=(-0.17, -0.08, 0.24), blade=(0.20, 0.40, 0.89),
                lf=(0.13, 0.24, 0.30), rf=(-0.17, 0.22, 0.02), lfp=-10.0, rfp=20.0)),
    (0.25, _key(hip=(0.0, -0.26, -0.08), lean=26.0, rh=(-0.16, -0.18, 0.22), blade=(0.24, 0.30, 0.92),
                lf=(0.14, 0.09, 0.28), rf=(-0.18, 0.09, -0.34))),
    (0.42, _STANCE),
]

# Struck in the chest: head and ribs go first, the hips follow, a foot catches
# the weight and the guard comes back. The pole never leaves the hands.
HIT = [
    (0.0, _STANCE),
    (0.05, _key(hip=(0.0, -0.08, -0.04), yaw=-20.0, twist=14.0, lean=-13.0,
                rh=(-0.20, -0.10, 0.06), blade=(0.48, 0.62, 0.62))),
    (0.13, _key(hip=(-0.02, -0.14, -0.12), yaw=-14.0, twist=20.0, lean=-18.0,
                rh=(-0.23, -0.12, 0.03), blade=(0.55, 0.66, 0.50),
                rf=(-0.19, 0.15, -0.30), rfp=18.0)),
    (0.24, _key(hip=(-0.02, -0.22, -0.11), yaw=-32.0, twist=0.0, lean=17.0,
                rh=(-0.20, -0.20, 0.10), blade=(0.36, 0.30, 0.88),
                rf=(-0.20, 0.09, -0.37))),
    (0.40, _key(hip=(0.0, -0.11, -0.04), lean=11.0, rf=(-0.18, 0.11, -0.25))),
    (0.55, _STANCE),
]

CLIPS = {
    "Pole_Thrust": THRUST,
    "Pole_Spin": SPIN,
    "Pole_Slam": SLAM,
    "Pole_Guard_Loop": GUARD,
    "Pole_Dodge_Left": _side_step(1),
    "Pole_Dodge_Right": _side_step(-1),
    "Pole_Dodge_Back": BACK_STEP,
    "Pole_Hit": HIT,
}
