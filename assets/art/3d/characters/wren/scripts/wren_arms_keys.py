"""Clips for the weapon families still to come: maul, flail, hook and line,
twin blades and crossbow (design/mechanics/armi-oggetti-valuta.md).

Same body frame and channels as wren_pole_keys.py. `lshaft` puts the left hand
on the haft; `lblade` gives it a weapon of its own; `sling` steers one-handed
grips by the wrist alone, so they never roll over. Blows land between 18 and 34
per cent of the clip, as the game stretches each clip over the move."""

from wren_pole_keys import _STANCE


def _make(base, drop=()):
    out = {k: v for k, v in _STANCE.items() if k not in drop}
    out.update(base)
    return out


def _on(base):
    def key(**changes):
        out = dict(base)
        out.update(changes)
        return out

    return key


def _breathing(base, seconds=2.0):
    """A looping stance: the hips and the weapon hand settle and rise."""
    keys = []
    for i, a in enumerate((0.0, 0.5, 1.0, 0.5, 0.0)):
        hip, rh, lh = base["hip"], base["rh"], base["lh"]
        keys.append((seconds * i / 4.0, dict(
            base, hip=(hip[0], hip[1] - 0.012 * a, hip[2]), lean=base["lean"] + 1.6 * a,
            rh=(rh[0], rh[1] - 0.012 * a, rh[2]), lh=(lh[0], lh[1] - 0.015 * a, lh[2]))))
    return keys


# --- Maul: slow, heavy, both hands low on the haft --------------------------------

MAUL = _make(dict(hip=(0.0, -0.10, -0.01), yaw=-30.0, lean=10.0, rh=(-0.16, -0.24, 0.12),
                  blade=(0.30, 0.72, 0.62), lshaft=0.17, smooth=1.0, lf=(0.17, 0.09, 0.20), rf=(-0.20, 0.09, -0.18)))
_m = _on(MAUL)

# A level blow from the right: the head trails, then overtakes the hips.
MAUL_SWING = [
    (0.0, MAUL),
    (0.22, _m(hip=(-0.07, -0.16, -0.08), yaw=-55.0, twist=-28.0, lean=6.0, rh=(-0.27, -0.14, -0.06),
              blade=(-0.80, 0.35, -0.48), lf=(0.17, 0.16, 0.24), lfp=14.0)),
    (0.34, _m(hip=(0.01, -0.20, 0.08), yaw=-6.0, twist=-18.0, lean=16.0, rh=(-0.17, -0.14, 0.22),
              blade=(-0.72, 0.08, 0.69), lf=(0.19, 0.09, 0.38))),
    (0.44, _m(hip=(0.07, -0.21, 0.11), yaw=28.0, twist=18.0, lean=20.0, rh=(0.02, -0.14, 0.28),
              blade=(0.72, 0.02, 0.69), lf=(0.19, 0.09, 0.38), rfy=-16.0, rfp=22.0)),
    (0.60, _m(hip=(0.08, -0.16, 0.06), yaw=46.0, twist=28.0, lean=14.0, rh=(0.12, -0.12, 0.17),
              blade=(0.92, 0.16, -0.36), lf=(0.19, 0.09, 0.38), rfy=-6.0, rfp=28.0)),
    (0.92, _m(hip=(0.03, -0.13, 0.02), yaw=2.0, twist=4.0, lean=12.0, rh=(-0.06, -0.22, 0.18),
              blade=(0.62, 0.50, 0.60), rfy=-30.0, rfp=6.0)),
    (1.20, MAUL),
]

# Overhead: the weight goes up slowly, hangs, and comes down with the knees.
MAUL_SLAM = [
    (0.0, MAUL),
    (0.18, _m(hip=(0.0, -0.05, -0.08), yaw=-18.0, lean=-4.0, rh=(-0.15, 0.04, 0.10),
              blade=(0.10, 0.99, 0.10), lf=(0.16, 0.18, 0.28), lfp=16.0, rhx=-0.9, rhy=-0.3, rhz=0.1)),
    (0.34, _m(hip=(0.0, -0.01, -0.06), yaw=-10.0, lean=-15.0, rh=(-0.13, 0.24, 0.08),
              blade=(0.04, 0.97, -0.20), lf=(0.16, 0.20, 0.36), lfp=22.0, rfp=16.0,
              rhx=-0.9, rhy=0.1, rhz=0.2, lhx=1.0, lhy=-0.5, lhz=0.1)),
    (0.44, _m(hip=(0.0, -0.16, 0.07), yaw=-4.0, lean=18.0, rh=(-0.10, 0.10, 0.30),
              blade=(0.02, 0.45, 0.89), lf=(0.17, 0.09, 0.44), rfy=-28.0)),
    (0.52, _m(hip=(0.0, -0.33, 0.14), yaw=-2.0, twist=4.0, lean=38.0, rh=(-0.09, -0.18, 0.27),
              blade=(0.02, -0.46, 0.89), lf=(0.17, 0.09, 0.44), rfy=-28.0, rfp=22.0)),
    (0.78, _m(hip=(0.0, -0.34, 0.14), yaw=-2.0, twist=4.0, lean=40.0, rh=(-0.09, -0.21, 0.26),
              blade=(0.02, -0.48, 0.88), lf=(0.17, 0.09, 0.44), rfy=-28.0, rfp=20.0)),
    (1.14, _m(hip=(0.0, -0.17, 0.05), yaw=-22.0, lean=18.0, rh=(-0.15, -0.23, 0.17),
              blade=(0.20, 0.30, 0.93), lf=(0.17, 0.12, 0.32), lfp=8.0)),
    (1.45, MAUL),
]

# --- Flail: two hands apart, the blows follow one another round the body ----------

FLAIL = _make(dict(hip=(0.0, -0.085, 0.0), yaw=-24.0, rh=(-0.20, -0.12, 0.12),
                   blade=(-0.20, 0.82, 0.54), lshaft=0.22, smooth=1.0))
_f = _on(FLAIL)

# Down from the right shoulder to the left hip.
FLAIL_CUT = [
    (0.0, FLAIL),
    (0.10, _f(hip=(-0.04, -0.09, -0.06), yaw=-42.0, twist=-18.0, lean=0.0, rh=(-0.25, 0.08, -0.02),
              blade=(-0.45, 0.75, -0.48), lf=(0.14, 0.14, 0.24), lfp=12.0)),
    (0.18, _f(hip=(0.01, -0.15, 0.07), yaw=-4.0, twist=0.0, lean=15.0, rh=(-0.15, -0.02, 0.28),
              blade=(-0.10, 0.45, 0.89), lf=(0.15, 0.09, 0.36))),
    (0.26, _f(hip=(0.05, -0.20, 0.10), yaw=20.0, twist=18.0, lean=24.0, rh=(0.0, -0.17, 0.30),
              blade=(0.55, -0.35, 0.76), lf=(0.15, 0.09, 0.36), rfy=-20.0, rfp=20.0)),
    (0.42, _f(hip=(0.06, -0.17, 0.07), yaw=34.0, twist=24.0, lean=18.0, rh=(0.09, -0.18, 0.20),
              blade=(0.90, -0.30, 0.30), lf=(0.15, 0.09, 0.36), rfy=-14.0, rfp=24.0)),
    (0.70, FLAIL),
]

# The return: from the left hip up and out to the right, without stopping.
FLAIL_RETURN = [
    (0.0, FLAIL),
    (0.10, _f(hip=(0.05, -0.16, 0.02), yaw=26.0, twist=22.0, lean=16.0, rh=(0.08, -0.18, 0.18),
              blade=(0.90, -0.20, 0.38))),
    (0.20, _f(hip=(0.0, -0.17, 0.08), yaw=-6.0, twist=2.0, lean=14.0, rh=(-0.10, -0.08, 0.30),
              blade=(0.20, 0.20, 0.96), lf=(0.15, 0.09, 0.34))),
    (0.30, _f(hip=(-0.05, -0.11, 0.05), yaw=-40.0, twist=-20.0, lean=4.0, rh=(-0.27, 0.06, 0.14),
              blade=(-0.80, 0.55, 0.24), lf=(0.15, 0.09, 0.34), rfp=10.0)),
    (0.46, _f(hip=(-0.05, -0.09, 0.0), yaw=-48.0, twist=-18.0, lean=2.0, rh=(-0.27, 0.08, 0.0),
              blade=(-0.55, 0.70, -0.45))),
    (0.72, FLAIL),
]

# A full turn of the haft over the head to clear a circle.
FLAIL_WHIRL = [
    (0.0, FLAIL),
    (0.14, _f(hip=(-0.03, -0.12, -0.04), yaw=-44.0, twist=-22.0, rh=(-0.24, 0.10, 0.0),
              blade=(-0.95, 0.30, -0.10), rhx=-1.0, rhy=-0.2, rhz=-0.1)),
    (0.27, _f(hip=(0.0, -0.10, 0.02), yaw=-20.0, twist=-8.0, lean=2.0, rh=(-0.20, 0.24, 0.14),
              blade=(-0.55, 0.70, -0.45), lhx=1.0, lhy=-0.6, lhz=0.0, rhx=-1.0, rhy=-0.2, rhz=0.0)),
    (0.45, _f(hip=(0.04, -0.12, 0.05), yaw=10.0, twist=12.0, lean=6.0, rh=(-0.10, 0.22, 0.24),
              blade=(0.72, 0.68, -0.12), lhx=1.0, lhy=-0.6, lhz=0.0)),
    (0.60, _f(hip=(0.02, -0.17, 0.09), yaw=28.0, twist=22.0, lean=16.0, rh=(0.02, -0.02, 0.30),
              blade=(0.72, 0.02, 0.69), rfy=-18.0, rfp=18.0)),
    (0.76, _f(hip=(0.03, -0.16, 0.06), yaw=34.0, twist=22.0, lean=15.0, rh=(0.08, -0.14, 0.22),
              blade=(0.94, -0.10, -0.32), rfy=-18.0, rfp=18.0)),
    (1.05, FLAIL),
]

# --- Hook and line: one hand casts, both bodies weight hauls ----------------------

HOOK = _make(dict(hip=(0.0, -0.075, 0.0), yaw=-34.0, rh=(-0.22, -0.20, 0.10), blade=(-0.10, -0.20, 0.97),
                  lh=(0.14, -0.10, 0.28), sling=1.0, rhx=-0.9, rhy=-0.5, rhz=-0.4), drop=("lshaft",))
_h = _on(HOOK)

HOOK_CAST = [
    (0.0, HOOK),
    (0.12, _h(hip=(-0.05, -0.13, -0.09), yaw=-56.0, twist=-20.0, lean=-6.0, rh=(-0.30, 0.20, -0.16),
              blade=(-0.20, 0.55, -0.81), lh=(0.14, 0.06, 0.44), rhx=-1.0, rhy=-0.1, rhz=-0.2)),
    (0.22, _h(hip=(0.0, -0.13, 0.08), yaw=-6.0, twist=10.0, lean=12.0, rh=(-0.17, 0.24, 0.34),
              blade=(0.0, 0.35, 0.94), lh=(0.24, -0.06, 0.20), lf=(0.14, 0.09, 0.40), rfp=18.0)),
    (0.34, _h(hip=(0.02, -0.17, 0.12), yaw=8.0, twist=16.0, lean=21.0, rh=(-0.06, 0.02, 0.46),
              blade=(0.0, -0.15, 0.99), lh=(0.28, -0.18, 0.0), lf=(0.14, 0.09, 0.40), rfy=-24.0, rfp=26.0)),
    (0.55, _h(hip=(0.01, -0.13, 0.08), yaw=-4.0, twist=8.0, lean=14.0, rh=(-0.10, -0.06, 0.40),
              blade=(0.0, 0.05, 1.0), lh=(0.06, -0.14, 0.30), lf=(0.14, 0.09, 0.40))),
    (0.80, HOOK),
]

# Both hands on the line, sit back, drag it in.
HOOK_HAUL = [
    (0.0, HOOK),
    (0.10, _h(hip=(0.0, -0.12, 0.10), yaw=-12.0, lean=20.0, rh=(-0.10, -0.08, 0.40), blade=(0.0, 0.0, 1.0),
              lh=(0.02, -0.12, 0.36), lf=(0.14, 0.09, 0.34))),
    (0.24, _h(hip=(-0.02, -0.24, -0.14), yaw=-34.0, twist=-14.0, lean=-10.0, rh=(-0.24, -0.14, 0.06),
              blade=(0.10, 0.15, 0.98), lh=(-0.06, -0.14, 0.24), lf=(0.15, 0.09, 0.34), rf=(-0.21, 0.09, -0.34))),
    (0.44, _h(hip=(-0.03, -0.25, -0.17), yaw=-46.0, twist=-20.0, lean=-14.0, rh=(-0.28, -0.14, -0.08),
              blade=(0.20, 0.20, 0.96), lh=(-0.12, -0.12, 0.14), lf=(0.15, 0.09, 0.34), rf=(-0.21, 0.09, -0.34),
              lfp=-14.0)),
    (0.80, HOOK),
]

# --- Twin blades: short, quick, one hand after the other ---------------------------

TWIN = _make(dict(hip=(0.0, -0.11, 0.0), yaw=-6.0, twist=0.0, lean=14.0, rh=(-0.21, -0.14, 0.22),
                  blade=(0.10, 0.55, 0.83), lh=(0.21, -0.14, 0.24), lblade=(-0.10, 0.55, 0.83), sling=1.0,
                  lf=(0.15, 0.09, 0.14), rf=(-0.16, 0.09, -0.12), lfy=16.0, rfy=-24.0,
                  rhx=-0.9, rhy=-0.6, rhz=-0.4, lhx=0.9, lhy=-0.6, lhz=-0.4), drop=("lshaft",))
_t = _on(TWIN)

# Right, then left, stepping in behind each point.
TWIN_JABS = [
    (0.0, TWIN),
    (0.07, _t(hip=(-0.05, -0.17, -0.11), yaw=-40.0, twist=-22.0, lean=6.0, rh=(-0.30, -0.08, -0.08), blade=(0.0, 0.20, 0.98))),
    (0.14, _t(hip=(0.01, -0.24, 0.20), yaw=30.0, twist=28.0, lean=28.0, rh=(-0.05, 0.0, 0.58),
              blade=(0.0, 0.05, 1.0), lh=(0.30, -0.12, -0.06), lf=(0.15, 0.09, 0.50), rfp=28.0)),
    (0.24, _t(hip=(0.02, -0.22, 0.17), yaw=24.0, twist=22.0, lean=22.0, rh=(-0.14, -0.08, 0.34),
              lh=(0.28, -0.06, -0.08), lblade=(-0.05, 0.20, 0.98), lf=(0.15, 0.09, 0.50))),
    (0.34, _t(hip=(0.0, -0.27, 0.24), yaw=-36.0, twist=-30.0, lean=30.0, rh=(-0.30, -0.12, -0.04),
              lh=(0.05, 0.0, 0.58), lblade=(0.0, 0.05, 1.0), lf=(0.15, 0.09, 0.50), lfy=8.0)),
    (0.60, TWIN),
]

# Both arms open wide, then close across each other.
TWIN_SCISSOR = [
    (0.0, TWIN),
    (0.13, _t(hip=(0.0, -0.03, -0.12), lean=-10.0, rh=(-0.44, 0.14, -0.02), blade=(-0.55, 0.45, 0.70),
              lh=(0.44, 0.14, -0.02), lblade=(0.55, 0.45, 0.70), rhx=-1.0, rhy=-0.2, lhx=1.0, lhy=-0.2)),
    (0.24, _t(hip=(0.0, -0.29, 0.22), lean=30.0, rh=(-0.04, -0.06, 0.42), blade=(0.55, -0.10, 0.83),
              lh=(0.04, -0.12, 0.42), lblade=(-0.55, -0.10, 0.83), lf=(0.16, 0.09, 0.52), rfp=20.0)),
    (0.38, _t(hip=(0.0, -0.30, 0.22), lean=32.0, rh=(0.06, -0.14, 0.34), blade=(0.80, -0.30, 0.52),
              lh=(-0.06, -0.18, 0.34), lblade=(-0.80, -0.30, 0.52), lf=(0.16, 0.09, 0.52), rfp=20.0)),
    (0.70, TWIN),
]

# --- Crossbow: stock to the shoulder, one heavy bolt --------------------------------

BOLT_AIM = _make(dict(hip=(0.0, -0.09, 0.0), yaw=-42.0, twist=4.0, lean=5.0, rh=(-0.18, -0.05, 0.14),
                      blade=(0.0, 0.02, 1.0), lshaft=0.22, lf=(0.15, 0.09, 0.24), rf=(-0.18, 0.09, -0.18),
                      lfy=8.0, rfy=-56.0, rhx=-1.0, rhy=-1.0, rhz=-0.3, lhx=0.5, lhy=-1.0, lhz=0.0,
                      # Elbow low: the wrist stays at ease and the bolt flies level.
                      kn=(0.0, 0.0, 1.0)))
_c = _on(BOLT_AIM)

BOLT_SHOT = [
    (0.0, BOLT_AIM),
    (0.06, _c(hip=(-0.02, -0.10, -0.07), lean=-7.0, twist=-4.0, rh=(-0.20, 0.00, 0.07), blade=(0.0, 0.30, 0.95))),
    (0.18, _c(hip=(-0.02, -0.13, -0.08), lean=-3.0, rh=(-0.20, -0.02, 0.08), blade=(0.0, 0.18, 0.98),
              rf=(-0.19, 0.09, -0.26))),
    (0.55, BOLT_AIM),
]

# Point down, foot in the stirrup, haul the string up with the back.
BOLT_RELOAD = [
    (0.0, BOLT_AIM),
    (0.35, _c(hip=(0.0, -0.20, 0.0), yaw=-10.0, twist=0.0, lean=42.0, rh=(-0.12, -0.34, 0.22),
              blade=(0.0, -0.94, 0.34), lshaft=0.16, lf=(0.10, 0.11, 0.30), lfp=16.0)),
    (0.75, _c(hip=(0.0, -0.26, -0.02), yaw=-8.0, twist=0.0, lean=48.0, rh=(-0.12, -0.42, 0.20),
              blade=(0.0, -0.96, 0.28), lshaft=0.10, lf=(0.10, 0.11, 0.30), lfp=20.0)),
    (1.15, _c(hip=(0.0, -0.06, -0.03), yaw=-14.0, twist=0.0, lean=2.0, rh=(-0.12, -0.14, 0.20),
              blade=(0.0, -0.85, 0.52), lshaft=0.12, lf=(0.12, 0.09, 0.30))),
    (1.55, _c(hip=(0.0, -0.09, 0.0), yaw=-30.0, lean=8.0, rh=(-0.14, -0.10, 0.20), blade=(0.05, -0.25, 0.97))),
    (1.90, BOLT_AIM),
]

CLIPS = {
    "Maul_Guard_Loop": _breathing(MAUL), "Maul_Swing": MAUL_SWING, "Maul_Slam": MAUL_SLAM,
    "Flail_Guard_Loop": _breathing(FLAIL), "Flail_Cut": FLAIL_CUT, "Flail_Return": FLAIL_RETURN,
    "Flail_Whirl": FLAIL_WHIRL,
    "Hook_Guard_Loop": _breathing(HOOK), "Hook_Cast": HOOK_CAST, "Hook_Haul": HOOK_HAUL,
    "Twin_Guard_Loop": _breathing(TWIN), "Twin_Jabs": TWIN_JABS, "Twin_Scissor": TWIN_SCISSOR,
    "Crossbow_Aim_Loop": _breathing(BOLT_AIM), "Crossbow_Shot": BOLT_SHOT, "Crossbow_Reload": BOLT_RELOAD,
}
