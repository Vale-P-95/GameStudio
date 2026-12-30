"""Raccoglie le mosse approvate del Wren definitivo in un solo GLB per il gioco, con le strade e le misure.

Uso: python3 al_gioco_nuovo.py <cartella wren/animazioni> <rig.blend> uscita.glb uscita.json [Nome=file ...]

Con Nome=file (senza .blend) scrive solo quelle mosse: cosi' estrazione e rinfodero stanno in wren_spada.glb.
Le mosse stanno gia' tutte sullo scheletro definitivo: qui si toglie dal bacino solo la strada che nel gioco fa il corpo
(corsa del salto, spinta dei colpi, percorso della capriola, altezza del volo) cosi' i piedi restano dove li mette la mossa.
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "corpo"))
FPS = 60
PARETE = 0.36  # metri dal muro al centro del corpo in salita: il raggio della capsula del gioco
CAPRIOLA = 1.0  # secondi della capriola nel gioco
SPINTA = 1.0  # metri al secondo nel caricamento dei colpi
A_GODOT = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
K, G, S = "appiglio-2912/mosse-ginocchio-nuovo/", "appiglio-2912/mosse-giacca-nuova/", "sorgenti-2912/"
MOSSE = {
    "Fermo": S + "fermo", "Guarda": S + "guarda", "Giacca": S + "giacca", "Spalle": S + "spalle",
    "Cammina": K + "cammina", "Corre": K + "corre", "Salta": "salta", "Salto_Lungo": S + "sl", "Discesa": S + "da",
    "Capriola": "capriola", "Colpo_Leggero": "colpo_leggero", "Colpo_Pesante": S + "cp",
    "Vault_Low": G + "scavalco_035", "Vault_Mid": G + "scavalco_09", "Vault_High": G + "scavalco_12",
    "Climb_Up": G + "arrampicata_ciclo", "Ledge_Pull": G + "appiglio_animazione",
}
VOLI = {"Salta": (33, 60), "Salto_Lungo": (15, 45), "Discesa": (32, 62)}  # primo e ultimo fotogramma in aria


def rig():
    return next(o for o in bpy.data.objects if o.type == "ARMATURE")


def misura(ob, n):
    """Bacino e punto piu' basso delle suole (rispetto al riposo) per ogni fotogramma."""
    bacino, suola, punte = [], [], []
    ossa = ob.data.bones
    for f in range(n):
        bpy.context.scene.frame_set(f)
        pb = ob.pose.bones
        bacino.append((ob.matrix_world @ pb["DEF-hips"].head)[:])
        z = []
        for q in "LR":
            for nome in ("DEF-foot.", "DEF-toe."):
                z.append((ob.matrix_world @ pb[nome + q].head).z - ossa[nome + q].head_local.z)
            z.append((ob.matrix_world @ pb["DEF-toe." + q].tail).z - ossa["DEF-toe." + q].tail_local.z)
        suola.append(min(z))
        punte.append(min((ob.matrix_world @ pb["DEF-toe." + q].head).z for q in "LR"))
    return np.array(bacino), np.array(suola), min(punte)


def spinta(carica, attivo, dopo, n):
    """Strada in avanti che il gioco fa fare al corpo in un colpo: SPINTA nel caricamento, `dopo` durante il colpo."""
    t = np.arange(n) / FPS
    return SPINTA * np.minimum(t, carica) + dopo * np.clip(t - carica, 0, attivo)


def da_togliere(nome, ob, n, dati):
    bacino, suola, punte = misura(ob, n)
    via = np.zeros((n, 3))
    t = np.arange(n) / FPS
    if nome == "Salta":
        c = np.pad(bacino[:, :2], ((9, 9), (0, 0)), "edge")
        via[:, :2] = np.stack([np.convolve(c[:, i], np.ones(19) / 19, "valid") for i in (0, 1)], 1)
    if nome in VOLI:
        a, b = VOLI[nome]
        via[a - 2 : b + 3, 2] = np.maximum(suola[a - 2 : b + 3], 0)
        dati |= {"stacco": a / FPS, "arrivo": b / FPS}
    if nome == "Capriola":
        lungo = -(bacino[int(CAPRIOLA * FPS), 1] - bacino[0, 1])
        u = np.minimum(t / CAPRIOLA, 1)
        via[:, 1] = -1.5 * lungo * (u - u**3 / 3)
        via[:, 0] = bacino[-1, 0] * np.minimum(t / t[-1], 1)
        dati |= {"strada": round(float(lungo), 3), "tempo": CAPRIOLA}
    if nome.startswith("Colpo"):
        m = {k.name: k.frame / FPS for k in [*bpy.context.scene.timeline_markers, *ob.animation_data.action.pose_markers]}
        carica, fine = m["colpo"], m["recupero"]
        tot = -(bacino[-1, 1] - bacino[0, 1])
        dopo = max((tot - SPINTA * carica) / (fine - carica), 0)
        via[:, 1] = -spinta(carica, fine - carica, dopo, n)
        dati |= {"carica": round(carica, 4), "attivo": round(fine - carica, 4), "recupero": round(t[-1] - fine, 4), "corsa": round(float(dopo), 3)}
        dati["concatena"] = round(m["concatena"], 4)
    if nome == "Climb_Up":
        via[:] = (0, PARETE, punte)
        dati["passo"] = float(ob.animation_data.action["passo"])
    return via


def main():
    cartella, partenza, uscita, scritto = sys.argv[1:5]
    import prova_presa

    letto, tutto = {}, {}
    scelte = dict(x.split("=") for x in sys.argv[5:]) or MOSSE
    for nome, file in scelte.items():
        bpy.ops.wm.open_mainfile(filepath=f"{cartella}/{file}.blend", load_ui=False)
        ob, n = rig(), bpy.context.scene.frame_end + 1
        dati = {"fps": FPS, "dura": round((n - 1) / FPS, 4)}
        via = da_togliere(nome, ob, n, dati)
        m = f"{cartella}/{file}_moto.json"
        if os.path.exists(m):
            dati |= {k: v for k, v in json.load(open(m)).items() if k in ("fasi", "cima", "profondo", "faccia_davanti", "faccia", "bordo", "avanti", "su")}
        m = f"{cartella}/{file}_fodero.json"  # fodero e corsa della spada, da estrae.py; tempi della presa, da raccogli.py
        if os.path.exists(m):
            dati |= json.load(open(m))
        riposo = ob.data.bones["DEF-hips"].matrix_local.to_3x3()
        pose = []
        for f in range(n):
            bpy.context.scene.frame_set(f)
            riga = {}
            for pb in ob.pose.bones:
                l, r, s = pb.matrix_basis.decompose()
                if pb.name == "DEF-hips":
                    l = l - riposo.inverted() @ (ob.matrix_world.to_3x3().inverted() @ Vector(via[f]))
                riga[pb.name] = (l, r, s)
            pose.append(riga)
        letto[nome], tutto[nome] = pose, dati
        if nome == "Colpo_Leggero":  # posto della spada quando la mano e' a riposo, nelle coordinate di Godot
            mano = ob.pose.bones["DEF-hand.R"]
            t = ob.data.bones["DEF-hand.R"].matrix_local @ (ob.matrix_world @ mano.matrix).inverted() @ prova_presa.spada(ob)
            tutto["spada"] = [[round(x, 5) for x in r] for r in A_GODOT @ t @ A_GODOT.inverted()]
        print(nome, n, {k: v for k, v in dati.items() if not isinstance(v, (list, dict))})
    bpy.ops.wm.open_mainfile(filepath=partenza, load_ui=False)
    ob = rig()
    for o in [o for o in bpy.data.objects if o is not ob]:
        bpy.data.objects.remove(o)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    bpy.context.scene.render.fps = FPS
    ob.animation_data_create()
    for nome, pose in letto.items():
        az = bpy.data.actions.new(nome)
        slot = az.slots.new(id_type="OBJECT", name=ob.name)
        ob.animation_data.action = az
        ob.animation_data.action_slot = slot
        canali = az.layers.new("pose").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
        n = len(pose)
        for pb in ob.pose.bones:
            pb.rotation_mode = "QUATERNION"
            q = np.array([p[pb.name][1][:] for p in pose])
            for i in range(1, n):
                if q[i] @ q[i - 1] < 0:
                    q[i] = -q[i]
            valori = {"rotation_quaternion": q, "location": np.array([p[pb.name][0][:] for p in pose]), "scale": np.array([p[pb.name][2][:] for p in pose])}
            if np.abs(valori["scale"] - 1).max() < 1e-4:
                del valori["scale"]
            if np.abs(valori["location"]).max() < 1e-6:
                del valori["location"]
            for via, v in valori.items():
                for i in range(v.shape[1]):
                    fc = canali.fcurves.new(f'pose.bones["{pb.name}"].{via}', index=i)
                    fc.keyframe_points.add(n)
                    fc.keyframe_points.foreach_set("co", np.stack([np.arange(n), v[:, i]], 1).ravel())
                    fc.keyframe_points.foreach_set("interpolation", [1] * n)
        az.use_fake_user = True
    ob.animation_data.action = None
    for pb in ob.pose.bones:
        pb.matrix_basis.identity()
    bpy.ops.export_scene.gltf(filepath=uscita, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_range=False, export_yup=True, export_optimize_animation_size=True)
    json.dump(tutto, open(scritto, "w"), separators=(",", ":"))
    print(sorted(a.name for a in bpy.data.actions), os.path.getsize(uscita))


if __name__ == "__main__":
    main()
