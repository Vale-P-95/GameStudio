"""Porta scavalco, salita e appiglio sullo scheletro del Wren che oggi sta nel gioco.

    python3 al_gioco.py <cartella delle mosse> <pacchetto di partenza .glb> uscita.glb uscita.json

I due scheletri hanno le stesse ossa ma proporzioni diverse (1,70 e 1,80 m, gambe e avambracci piu' corti). La figura si riduce tutta
attorno al punto di presa: muro, bordo e terra restano dove sono. Poi braccia e gambe si richiudono con due ossa, cosi' mani e piedi
arrivano nello stesso punto. L'uscita .json ha le strade del corpo, gia' ridotte, lette da `src/gameplay/player/wren_moves.gd`.
Quando nel gioco ci sara' il Wren nuovo bastera' rifarlo con RIDUCE = 1 e il suo scheletro.
"""

import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

RIDUCE = 0.88
BUSTO = 0.085  # metri: il busto vecchio e' piu' lungo e le gambe piu' corte, quindi il bacino sta piu' giu' lungo la schiena
PARETE = 0.36  # metri dal muro al centro del corpo in salita: il raggio della capsula del gioco
MOSSE = {
    "Vault_Low": "scavalco_035",
    "Vault_Mid": "scavalco_09",
    "Vault_High": "scavalco_12",
    "Climb_Up_Loop": "arrampicata_ciclo",
    "Ledge_Pull": "appiglio_animazione",
}
VERSO = {}  # osso -> osso che ne segna la direzione
for q in "LR":
    VERSO |= {f"DEF-upper_arm.{q}": f"DEF-forearm.{q}", f"DEF-forearm.{q}": f"DEF-hand.{q}", f"DEF-hand.{q}": f"DEF-f_middle.01.{q}"}
    VERSO |= {f"DEF-thigh.{q}": f"DEF-shin.{q}", f"DEF-shin.{q}": f"DEF-foot.{q}", f"DEF-foot.{q}": f"DEF-toe.{q}"}
    for d in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb"):
        VERSO |= {f"DEF-{d}.01.{q}": f"DEF-{d}.02.{q}", f"DEF-{d}.02.{q}": f"DEF-{d}.03.{q}"}


def scheletro():
    return next(o for o in bpy.data.objects if o.type == "ARMATURE")


def leggi(file):
    """Per ogni fotogramma: giro di ogni osso rispetto al riposo e posto della sua testa, in metri."""
    bpy.ops.wm.open_mainfile(filepath=file)
    ob, sc = scheletro(), bpy.context.scene
    n = int(ob.animation_data.action.frame_range[1]) + 1
    w = ob.matrix_world
    riposo = {b.name: w @ b.matrix_local for b in ob.data.bones}
    pose = []
    for f in range(n):
        sc.frame_set(f)
        pose.append({b.name: ((w @ b.matrix).to_quaternion() @ riposo[b.name].to_quaternion().inverted(), w @ b.head) for b in ob.pose.bones})
    return {k: v.translation.copy() for k, v in riposo.items()}, pose


def base(ossa, nome):
    """Terna della mano: verso le dita e verso il mignolo. Per le altre ossa basta il verso."""
    q = nome[-1]
    a = (ossa[VERSO[nome]] - ossa[nome]).normalized()
    b = (ossa[f"DEF-f_pinky.01.{q}"] - ossa[f"DEF-f_index.01.{q}"]).normalized()
    c = a.cross(b).normalized()
    return Matrix((a, c.cross(a), c)).transposed()


def raddrizza(vecchie, nuove):
    """Giro che porta il riposo vecchio nel verso del riposo nuovo, osso per osso."""
    esce = {}
    for o in vecchie:
        if "DEF-hand" in o:
            esce[o] = (base(nuove, o) @ base(vecchie, o).transposed()).to_quaternion()
        elif o in VERSO and VERSO[o] in vecchie:
            esce[o] = (vecchie[VERSO[o]] - vecchie[o]).rotation_difference(nuove[VERSO[o]] - nuove[o])
        elif o[:-4] + "2" + o[-2:] in esce and ".03." in o:  # l'ultima falange segue la seconda
            esce[o] = esce[o.replace(".03.", ".02.")]
        else:
            esce[o] = Quaternion()
        if ".03." in o:
            esce[o] = esce.get(o.replace(".03.", ".02."), Quaternion())
    return esce


def due_ossa(a, meta, gomito, l1, l2):
    """Gomito o ginocchio che porta a `meta`, dalla parte di quello vero."""
    d = meta - a
    lungo = min(d.length, (l1 + l2) * 0.999)
    d.normalize()
    x = (l1 * l1 - l2 * l2 + lungo * lungo) / (2 * lungo)
    fuori = gomito - a
    fuori = (fuori - d * fuori.dot(d)).normalized()
    return a + d * x + fuori * max(l1 * l1 - x * x, 0.0) ** 0.5, a + d * lungo


def main():
    cartella, partenza, uscita, dati = sys.argv[1:5]
    lette = {}
    for nome, file in MOSSE.items():
        lette[nome] = leggi(f"{cartella}/{file}.blend")
        m = f"{cartella}/{file}_moto.json"
        lette[nome] += (json.load(open(m)) if os.path.exists(m) else {},)
        if nome == "Climb_Up_Loop":
            az = scheletro().animation_data.action
            lette[nome][2].update({"passo": float(az["passo"]), "fps": 60})
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=partenza)
    ob = scheletro()
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    for t in list(ob.animation_data.nla_tracks) if ob.animation_data else []:
        ob.animation_data.nla_tracks.remove(t)
    w = ob.matrix_world
    vecchie = {b.name: w @ b.matrix_local for b in ob.data.bones}
    posti = {k: v.translation.copy() for k, v in vecchie.items()}
    ordine = [b.name for b in ob.data.bones]  # prima i genitori
    padre = {b.name: b.parent.name if b.parent else None for b in ob.data.bones}
    lunga = {o: (posti[VERSO[o]] - posti[o]).length for o in VERSO if VERSO[o] in posti}
    strade, manca = {}, {}
    bpy.context.scene.render.fps = 60
    for nome, (nuove, pose, moto) in lette.items():
        giusto = raddrizza(posti, nuove)
        # in salita il file ha l'origine sul muro; nel gioco sta sotto il corpo, coi piedi a terra
        sposta = Vector()
        if nome == "Climb_Up_Loop":
            sposta = Vector((0, -PARETE, -RIDUCE * min(x[f"DEF-toe.{q}"][1].z for x in pose for q in "LR")))
        az = bpy.data.actions.new(nome)
        ob.animation_data_create().action = az
        peggio, ultimo = {}, {}
        for f, posa in enumerate(pose):
            giri = {o: posa[o][0] @ giusto[o] for o in ordine if o in posa}
            su = posa["DEF-hips"][0] @ Vector((0, 0, 1))
            teste = {"DEF-hips": posa["DEF-hips"][1] * RIDUCE - su * BUSTO}
            for o in ordine:
                if o in giri and o != "DEF-hips" and padre[o] in teste:
                    teste[o] = teste[padre[o]] + giri[padre[o]] @ (posti[o] - posti[padre[o]])
            for q in "LR":
                for uno, due, tre in (("upper_arm", "forearm", "hand"), ("thigh", "shin", "foot")):
                    uno, due, tre = (f"DEF-{x}.{q}" for x in (uno, due, tre))
                    meta = posa[tre][1] * RIDUCE
                    if tre.startswith("DEF-foot"):  # la caviglia sta alla sua altezza vera dalla suola
                        meta = meta + posa[tre][0] @ Vector((0, 0, posti[tre].z - nuove[tre].z * RIDUCE))
                    a = teste[uno]
                    b, c = due_ossa(a, meta, a + (posa[due][1] - posa[uno][1]), lunga[uno], lunga[due])
                    peggio[tre] = max(peggio.get(tre, (0, 0)), (round(1000 * (c - meta).length), f))
                    for o, da, fino in ((uno, a, b), (due, b, c)):
                        giri[o] = (giri[o] @ (posti[VERSO[o]] - posti[o])).rotation_difference(fino - da) @ giri[o]
                    teste[due], teste[tre] = b, c
            assoluti = {o: giri.get(o, Quaternion()) @ vecchie[o].to_quaternion() for o in ordine}
            for o in ordine:
                pb = ob.pose.bones[o]
                pb.rotation_mode = "QUATERNION"
                if o not in giri:
                    continue
                sopra = assoluti[padre[o]] if padre[o] else w.to_quaternion()
                locale = vecchie[padre[o]].to_quaternion().inverted() @ vecchie[o].to_quaternion() if padre[o] else Quaternion()
                r = (sopra @ locale).inverted() @ assoluti[o]
                if o in ultimo and ultimo[o].dot(r) < 0:
                    r.negate()
                pb.rotation_quaternion = ultimo[o] = r
                pb.keyframe_insert("rotation_quaternion", frame=f)
            pb = ob.pose.bones["DEF-hips"]
            pb.location = vecchie["DEF-hips"].to_quaternion().inverted() @ (teste["DEF-hips"] + sposta - posti["DEF-hips"])
            pb.keyframe_insert("location", frame=f)
        az.use_fake_user = True
        manca[nome] = peggio
        ridotti = {k: v for k, v in moto.items() if k in ("fps", "fasi")}
        ridotti["dura"] = round((len(pose) - 1) / 60, 4)
        for k in ("cima", "profondo", "faccia_davanti", "faccia", "bordo", "passo"):
            if k in moto:
                ridotti[k] = round(moto[k] * RIDUCE, 4)
        for k in ("avanti", "su"):
            if k in moto:
                ridotti[k] = [round(x * RIDUCE, 4) for x in moto[k]]
        strade[nome.removesuffix("_Loop")] = ridotti
        # riprova: la mano e il piede dello scheletro vero stanno dove si e' calcolato
        bpy.context.scene.frame_set(len(pose) // 2)
        print(nome, "fotogrammi", len(pose), "manca mm (fotogramma)", {k[4:]: v for k, v in peggio.items()})
    ob.animation_data.action = None
    for pb in ob.pose.bones:
        pb.matrix_basis.identity()
    bpy.ops.export_scene.gltf(filepath=uscita, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_range=False, export_yup=True)
    with open(dati, "w") as f:
        json.dump(strade, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
