"""I polsini rovesciati seguono l'avambraccio, non mezza piega del gomito.

Il risvolto della giacca sta tutto sotto il gomito ma era legato per meta' all'osso `elbow`, che gira di meta' angolo:
a braccio piegato la pelle dell'avambraccio lo attraversava e lasciava un orlo a denti. Qui il risvolto prende gli stessi
pesi della pelle che copre e la piega si chiude tutta nel cuoio, fra 9 cm sopra e 2 cm sotto il gomito.
Cambiano solo i pesi delle maniche di w_giacca: ossa, posa di riposo e pesi della pelle restano uguali.

Uso: python3 66_polsini.py ingresso.blend uscita.blend
"""

import sys

import bpy
import numpy as np

SOPRA = (-0.095, -0.015)  # metri lungo il braccio dal gomito: qui si passa dal braccio al gomito
SOTTO = (-0.020, 0.022)  # e qui dal gomito all'avambraccio; il risvolto comincia a 0.025
ORLO = 0.079  # metri dal gomito: dove finisce il risvolto; a destra una linguetta ne usciva di quasi 2 cm
RAGGIO = 0.115  # metri dall'asse del braccio: oltre e' il corpo della giacca


def sfuma(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
ossa = bpy.data.objects["Wren"].data.bones
giacca = bpy.data.objects["w_giacca"]
gruppi = giacca.vertex_groups
for lato, segno, mano in (("R", -1, "wren_mano_dx"), ("L", 1, "wren_mano_sx")):
    gomito, polso = (np.array(ossa[f"DEF-{n}.{lato}"].head_local) for n in ("forearm", "hand"))
    asse = (polso - gomito) / np.linalg.norm(polso - gomito)
    # quota di tw1 nella pelle lungo l'avambraccio: il risvolto torce insieme a lei
    pelle = bpy.data.objects[mano]
    nomi = {g.index: g.name for g in pelle.vertex_groups}
    righe = []
    for v in pelle.data.vertices:
        t = (np.array(v.co) - gomito) @ asse
        if t < 0.1:
            w = {nomi[g.group]: g.weight for g in v.groups}
            righe.append((t, w.get(f"DEF-forearm.tw1.{lato}", 0) + w.get(f"DEF-forearm.tw2.{lato}", 0)))
    righe = np.array(sorted(righe))
    torce = np.polyfit(righe[:, 0], righe[:, 1], 1)
    braccio = [g for g in gruppi if g.name.endswith("." + lato) and "arm" in g.name or g.name in (f"DEF-elbow.{lato}", f"elbow.{lato}")]
    piega = [g for g in braccio if "elbow" in g.name][0]
    su = {g.index: g for g in braccio if "upper_arm" in g.name}
    indici = {g.index for g in braccio}
    # la linguetta: ogni settore del risvolto che supera l'orlo rientra, stringendo solo la stoffa oltre meta' risvolto
    a1 = np.cross(asse, (0, 0, 1))
    a1 /= np.linalg.norm(a1)
    a2 = np.cross(asse, a1)
    lembo = []
    for v in giacca.data.vertices:
        d = np.array(v.co) - gomito
        t = d @ asse
        if v.co.x * segno > 0 and 0.045 < t < 0.12 and np.linalg.norm(d - t * asse) < 0.08:
            lembo.append((v.index, t, np.degrees(np.arctan2(d @ a2, d @ a1))))
    lembo = np.array(lembo)
    fine = np.array([lembo[np.abs((lembo[:, 2] - g + 180) % 360 - 180) < 9][:, 1].max(initial=0) for g in range(-180, 180, 5)])
    fuori = np.maximum(fine - ORLO, 0)
    fuori = np.maximum(fuori, np.convolve(np.r_[fuori[-3:], fuori, fuori[:3]], np.ones(7) / 7, "valid"))
    for i, t, g in lembo:
        k = np.interp((g + 180) % 360, np.arange(0, 365, 5), np.r_[fuori, fuori[0]])
        q = giacca.data.vertices[int(i)]
        q.co = np.array(q.co) - asse * k * np.clip((t - 0.045) / (ORLO + k - 0.045), 0, 1)
    print(f"risvolto {lato}: rientrato al massimo di {fuori.max() * 1000:.0f} mm")
    mossi = 0
    for v in giacca.data.vertices:
        d = np.array(v.co) - gomito
        t = d @ asse
        if v.co.x * segno < 0 or t < SOPRA[0] or np.linalg.norm(d - t * asse) > RAGGIO:
            continue
        w = {g.group: g.weight for g in v.groups}
        quota = sum(w.get(i, 0) for i in indici)
        if quota < 0.3:
            continue
        sotto = sfuma(*SOTTO, t)
        sopra = min(1 - sfuma(*SOPRA, t), 1 - sotto)
        tw = float(np.clip(np.polyval(torce, t), 0, 1))
        nuovi = {gruppi[f"DEF-forearm.{lato}"].index: sotto * (1 - tw), gruppi[f"DEF-forearm.tw1.{lato}"].index: sotto * tw}
        alti = {i: w.get(i, 0) for i in su}
        somma = sum(alti.values())
        if somma < 1e-4:
            alti, somma = {gruppi[f"DEF-upper_arm.tw3.{lato}"].index: 1.0}, 1.0
        for i, q in alti.items():
            nuovi[i] = sopra * q / somma
        nuovi[piega.index] = max(1 - sotto - sopra, 0)
        for i in indici:
            q = nuovi.get(i, 0) * quota
            if q > 1e-4:
                gruppi[i].add([v.index], q, "REPLACE")
            elif i in w:
                gruppi[i].remove([v.index])
        mossi += 1
    print(f"polsino {lato}: {mossi} vertici")
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=False)
