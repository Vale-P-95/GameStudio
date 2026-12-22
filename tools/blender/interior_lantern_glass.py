"""Vetri delle lanterne e funghi luminosi negli interni: scrive in UV2 (3, altezza 0-1) sui vetri e (4, luce) sui cappelli, cosi' lo shader
interior_glow li sfuma pixel per pixel e restano giusti anche quando Godot semplifica il modello da lontano. I vetri si riconoscono dai
cinque colori di lamp(), i cappelli dalla tinta di mushroom().

Uso da solo su GLB gia' fatti: python tools/blender/interior_lantern_glass.py file.glb…"""
import json, struct, sys
import numpy as np

ROWS = (('#A8440E', 0.), ('#EE8420', .227), ('#FFE9A6', .455), ('#FFBE4A', .682), ('#B9520F', 1.))
CAP = '#4FAFAE'


def _tint(code, base=.80, sat=.80):
    """Come hx() di village_kit/parts.py: la tinta che lamp() scrive nei vertici."""
    c = np.array([int(code[i:i+2], 16)/255. for i in (1, 3, 5)])**2.2; g = c @ (.3, .59, .11)
    return (g+(c-g)*sat)/base


def mark(g, data):
    """Segna i vetri dentro data (bytearray del blocco binario). Ritorna quanti vertici ha segnato."""
    keys = np.array([np.minimum(_tint(c)*q, 1.) for c, _ in ROWS for q in (1., .62)]); high = np.array([h for _, h in ROWS for _q in (1, 2)]); done = 0

    def view(i, t, k):
        a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]
        return np.frombuffer(data, t, a["count"]*k, v.get("byteOffset", 0)+a.get("byteOffset", 0)).reshape(-1, k)
    for m in g["meshes"]:
        for p in m["primitives"]:
            at = p["attributes"]
            if "material" not in p or "TEXCOORD_1" not in at or "Glow" not in g["materials"][p["material"]]["name"]: continue        # le collisioni non hanno materiali
            c = view(at["COLOR_0"], "<u2", 4)[:, :3]/65535.; uv2 = view(at["TEXCOORD_1"], "<f4", 2)
            d = np.abs(c[:, None]-keys[None]).max(axis=2); row = d.argmin(axis=1); ok = (d.min(axis=1) < .012) & (np.abs(uv2[:, 0]) < .1)
            uv2[ok, 0] = 3.; uv2[ok, 1] = high[row[ok]]; done += int(ok.sum())
            top = c.max(axis=1); cap = _tint(CAP, 1., 1.); lit = (np.abs(c/np.maximum(top, 1e-4)[:, None]-cap/cap.max()).max(axis=1) < .02) & (np.abs(uv2[:, 0]) < .1) & (top > .05)
            uv2[lit, 0] = 4.; uv2[lit, 1] = np.minimum(top[lit]/cap.max(), 1.); done += int(lit.sum())
    return done


def main():
    for path in sys.argv[1:]:
        b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20+n]); data = bytearray(b[28+n:]); k = mark(g, data)
        if k: open(path, "wb").write(b[:28+n]+bytes(data))
        print(path.split("/")[-1], k)


if __name__ == "__main__": main()
