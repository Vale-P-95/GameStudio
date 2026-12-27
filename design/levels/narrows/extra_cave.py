"""Narrows: la grotta-approdo della riva ovest (tavola narrows-dettagli-3-angoli.jpg, primo riquadro).

Un contrafforte di roccia addossato alla rupe a nord delle palafitte, dove il fondale scende: arco sul mare, pontile, scala scavata che
sale al belvedere con la panca e il deposito delle reti. Ci si arriva a piedi lungo la spiaggia, dalla porta a sud (-36.9, -76).
I tre pezzi (tools/blender/village_kit/late_cave.py) hanno la stessa origine: pelo dell'acqua, fronte a est verso il porto.
"""
from gen_strait import SEA

O = (-33.0, -84.0)                                   # la stessa di _cave_O nel modello
REMOVE = [
    ("mountain_gorge_rock_a", -22.35, -82.48),       # scoglio davanti all'arco: chiudeva l'uscita alla barca
    ("coast_kelp", -47.43, -60.11), ("coast_kelp", -44.09, -69.22), ("coast_kelp", -43.18, -67.26), ("coast_kelp", -36.05, -71.7),       # sulla via della grotta
]
CLEAR = [(-34.0, -84.0, 12.0), (-37.0, -72.5, 3.5), (-42.0, -67.6, 3.5), (-46.3, -60.0, 3.0), (-48.4, -53.0, 3.0)]
LAMPS = []
#          lanterne del modello: X, Y del pezzo, quota sul pelo dell'acqua, forza, raggio
LANTERNS = [(1.55, 3.7, 2.25, 3.0, 9.0), (-4.2, 1.5, 2.0, 2.4, 8.0), (3.46, -6.93, 1.0, 1.8, 7.0), (6.5, -6.5, 6.2, 1.8, 7.0)]
POSTS = [(-47.6, -56.8, 60), (-39.2, -70.9, 40)]     # lampioni lungo la spiaggia, uno in vista dell'altro


def objects(ground):
    out = [dict(k=k, x=O[0], z=O[1], yaw=90.0, zone="cove", y=SEA) for k in ("coast_cove_rock", "coast_cove_landing", "coast_cove_lookout")]
    out.append(dict(k="coast_rowboat_teal", x=-27.6, z=-83.75, yaw=6.0, zone="cove", y=round(SEA - 0.2, 2)))
    out += [dict(k="marsh_lamp_post", x=x, z=z, yaw=float(yaw), zone="cove", y=round(ground(x, z), 2)) for x, z, yaw in POSTS]
    out += [dict(k=k, x=x, z=z, yaw=float(yaw), zone="cove", y=round(ground(x, z), 2), s=s) for k, x, z, yaw, s in (
        ("marsh_net_rack", -43.4, -70.0, 65, 1.0), ("marsh_fish_traps", -32.8, -71.4, 200, 1.0), ("coast_far_mossrock", -31.0, -73.3, 210, 0.9))]
    LAMPS[:] = [[x, z, 2.3, "#FFB058", 2.0, 8.0] for x, z, _ in POSTS]
    for bx, by, z, power, reach in LANTERNS:
        x, w = O[0] - by, O[1] - bx
        LAMPS.append([round(x, 2), round(w, 2), round(SEA + z - ground(x, w), 2), "#FFB058", power, reach])
    return out
