"""Esporta un colpo per rifinirlo altrove: GLB con lo scheletro, fasi e traiettoria della lama per scie ed effetti.

Uso: python3 esporta_colpo.py colpo.blend spada.glb cartella
Scrive <mossa>.blend (sorgente con chiavi e segnalibri), <mossa>.glb e <mossa>.json.
Le coordinate del JSON sono quelle di Godot: y in alto, z avanti a Wren, x alla sua sinistra, metri.
"""

import json
import os
import shutil
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "corpo"))

A_GODOT = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
FILO_DA = 0.10  # metri dal pomolo in cui comincia il filo, appena sopra la guardia


def punta(spada):
    """Quota della punta lungo la lama, nelle coordinate della spada."""
    return max(v.co.z for v in spada.data.vertices)


def traccia(scena, corpo, matrice, alta):
    """Per ogni fotogramma: base e punta della lama e velocita' della punta."""
    basi, punte = [], []
    for f in range(scena.frame_end + 1):
        scena.frame_set(f)
        m = A_GODOT @ matrice(corpo)
        basi.append((m @ Vector((0, 0, FILO_DA)))[:])
        punte.append((m @ Vector((0, 0, alta)))[:])
    velocita = np.linalg.norm(np.gradient(np.array(punte), axis=0), axis=1) * scena.render.fps
    return np.round(basi, 4).tolist(), np.round(punte, 4).tolist(), np.round(velocita, 2).tolist()


def main(sorgente, file_spada, cartella):
    import prova_presa

    bpy.ops.wm.open_mainfile(filepath=sorgente)
    scena = bpy.context.scene
    corpo = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    azione = corpo.animation_data.action
    nome = azione.name
    os.makedirs(cartella, exist_ok=True)
    shutil.copyfile(sorgente, os.path.join(cartella, nome + ".blend"))

    bpy.ops.import_scene.gltf(filepath=file_spada)
    spada = next(o for o in bpy.context.selected_objects if o.type == "MESH")
    basi, punte, velocita = traccia(scena, corpo, prova_presa.spada, punta(spada))
    scena.frame_set(0)
    presa = A_GODOT @ prova_presa.spada(corpo) @ A_GODOT.inverted()
    fps = scena.render.fps
    dati = {
        "mossa": nome,
        "fps": fps,
        "fotogrammi": scena.frame_end + 1,
        "fasi": {m.name: {"fotogramma": m.frame, "secondi": round(m.frame / fps, 3)} for m in azione.pose_markers},
        "spada_al_fotogramma_0": [list(r) for r in presa],
        "lama_base": basi,
        "lama_punta": punte,
        "punta_metri_al_secondo": velocita,
    }
    with open(os.path.join(cartella, nome + ".json"), "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False)

    bpy.ops.object.select_all(action="DESELECT")
    corpo.hide_set(False)
    corpo.select_set(True)
    for altra in [a for a in bpy.data.actions if a != azione]:
        bpy.data.actions.remove(altra)
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(cartella, nome + ".glb"),
        use_selection=True,
        export_format="GLB",
        export_animation_mode="ACTIVE_ACTIONS",
        export_force_sampling=True,
        export_optimize_animation_size=False,
    )
    print(nome, dati["fasi"], "punta al massimo", max(velocita), "m/s")


if __name__ == "__main__":
    main(*sys.argv[1:4])
