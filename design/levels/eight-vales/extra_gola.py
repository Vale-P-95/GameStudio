"""La gola (tavola 04-eight-vales-bambu): roccia scavata dietro le due cascate, al posto del terreno a gradoni."""
import gen_vale as vale
from gen_vale import g

LAMPS, SMOKES = [], []


def objects(ground):
    out = []
    for fall, kind in ((vale.UPPER_FALL, "mountain_fall_wall_high"), (vale.LOWER_FALL, "mountain_fall_wall_low")):
        out.append(dict(k=kind, x=fall["u"], y=round(fall["foot"] - 0.35, 2), z=g((0, fall["lip"]))[1], yaw=0, zone="gorge"))
    return out
