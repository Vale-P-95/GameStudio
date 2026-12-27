"""Sling clips for wren_blade_combat.py: the whirl overhead and the cast.

Same body frame and channels as wren_pole_keys.py; `blade` is where the cords
leave the fist. The whirl is computed frame by frame, so it turns at an even
speed. The game starts Sling_Throw at its release (player_animator.THROW_RELEASE,
0.17 s): the stone is already flying when the clip begins to show."""

import math

from wren_pole_keys import _STANCE

FPS = 60
TURN = 0.5  # seconds for one turn of the sling
RELEASE = 0.17

_AIM = dict(_STANCE)
del _AIM["lshaft"]
_AIM.update(
    hip=(0.0, -0.09, 0.0), yaw=-52.0, twist=-8.0, lean=4.0,
    lf=(0.14, 0.09, 0.26), rf=(-0.18, 0.09, -0.22), lfy=4.0, rfy=-64.0,
    # The free arm points at the mark.
    lh=(0.16, 0.10, 0.50), rhx=-1.0, rhy=-0.05, rhz=-0.2,
    # The wrist alone steers the cords (wren_blade_combat.wrist_only).
    sling=1.0,
)


def _key(**changes):
    out = dict(_AIM)
    out.update(changes)
    return out


def _whirl(t):
    """The fist circles above and beside the head, the cords point outward; hips
    and shoulders answer each turn a little late."""
    a = math.pi - 2.0 * math.pi * t / TURN
    answer = a + 0.9
    return _key(
        rh=(-0.25 + 0.08 * math.cos(a), 0.47 + 0.015 * math.sin(a), -0.06 + 0.08 * math.sin(a)),
        blade=(0.75 * math.cos(a), 0.70, 0.75 * math.sin(a)),
        hip=(0.022 * math.cos(answer), -0.09 - 0.008 * math.sin(2.0 * answer), 0.022 * math.sin(answer)),
        yaw=-52.0 + 4.0 * math.cos(answer), twist=-8.0 + 7.0 * math.sin(answer),
        lean=4.0 + 3.0 * math.sin(answer),
        lh=(0.16, 0.10 + 0.015 * math.sin(answer), 0.50),
    )


AIM = [(f / FPS, _whirl(f / FPS)) for f in range(round(2.0 * TURN * FPS) + 1)]

THROW = [
    (0.0, _whirl(RELEASE * 0.5)),
    # One last wide turn behind the head, weight loading the back leg.
    (0.09, _key(hip=(-0.04, -0.14, -0.09), yaw=-66.0, twist=-20.0, lean=-4.0,
                rh=(-0.34, 0.34, -0.14), blade=(-0.55, 0.30, -0.78), lh=(0.14, 0.14, 0.48))),
    # Cast: hips and chest open, the arm comes over in front.
    (RELEASE, _key(hip=(0.0, -0.13, 0.09), yaw=-10.0, twist=12.0, lean=13.0,
                   rh=(-0.18, 0.28, 0.36), blade=(0.02, 0.28, 0.96), lh=(0.26, 0.0, 0.26),
                   lf=(0.14, 0.09, 0.40), rfy=-34.0, rfp=20.0)),
    # The arm carries on down across the body and drags the shoulders round.
    (0.27, _key(hip=(0.03, -0.18, 0.13), yaw=18.0, twist=22.0, lean=24.0,
                rh=(0.02, -0.04, 0.38), blade=(0.55, -0.48, 0.68), lh=(0.34, -0.18, -0.04),
                lf=(0.14, 0.09, 0.40), rfy=-22.0, rfp=30.0)),
    (0.40, _key(hip=(0.03, -0.16, 0.10), yaw=20.0, twist=18.0, lean=19.0,
                rh=(0.10, -0.20, 0.24), blade=(0.62, -0.72, 0.30), lh=(0.32, -0.24, -0.06),
                lf=(0.14, 0.09, 0.40), rfy=-24.0, rfp=18.0)),
    (0.66, _key(hip=(0.0, -0.05, 0.02), yaw=-18.0, twist=-4.0, lean=6.0,
                rh=(-0.24, -0.34, 0.06), blade=(0.0, -0.96, 0.28), lh=(0.24, -0.34, 0.06),
                lf=(0.13, 0.09, 0.24), rf=(-0.17, 0.09, -0.18), rfy=-40.0)),
]

CLIPS = {"Sling_Aim_Loop": AIM, "Sling_Throw": THROW}
