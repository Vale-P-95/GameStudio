"""Aggiunge con Flow un ondeggiamento a una catena di ossa (coda, mantello, stendardo) e lo cuoce in chiavi.

Esempio:
    python flow_sway.py creature.glb uscita.glb --bones tail_ --action Idle

Serve Blender come modulo Python (pip install bpy) o `blender -b -P flow_sway.py -- ...`.
Il file di ingresso non viene modificato. L'uscita contiene solo l'azione cotta.
La frequenza è arrotondata a un numero intero di onde nella clip, altrimenti il loop salta
(con i valori predefiniti di Flow la punta della coda del bonnacon salta di 30 cm).
"""

import argparse
import sys
from pathlib import Path

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cache = Path.home() / ".cache/gamestudio/blender-addons"
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--bones", required=True, help="prefisso delle ossa della catena, es. tail_")
    parser.add_argument("--action", required=True, help="clip su cui lavorare, es. Idle")
    parser.add_argument("--amplitude", type=float, default=6.0, help="gradi per osso")
    parser.add_argument("--waves", type=int, default=1, help="onde complete nella clip")
    parser.add_argument("--delay", type=float, default=25.0, help="ritardo fra base e punta")
    parser.add_argument("--addons", type=Path, default=cache, help="cartella riempita da fetch.sh")
    return parser.parse_args(argv)


def main():
    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sys.path.insert(0, str(args.addons))
    import flow

    bpy.context.preferences.addons.new().module = "flow"
    flow.register()
    bpy.ops.import_scene.gltf(filepath=str(args.source.resolve()))

    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    action = next((a for a in bpy.data.actions if a.name.startswith(args.action)), None)
    if action is None:
        sys.exit(f"Azione {args.action} assente: {[a.name for a in bpy.data.actions]}")
    for track in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(track)
    rig.animation_data.action = action
    if action.slots:
        rig.animation_data.action_slot = action.slots[0]

    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = (int(f) for f in action.frame_range)
    seconds = (scene.frame_end - scene.frame_start) / scene.render.fps

    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    chain = [b for b in rig.pose.bones if b.name.startswith(args.bones)]
    if not chain:
        sys.exit(f"Nessun osso che inizi con {args.bones}")
    for bone in rig.pose.bones:
        bone.select = bone in chain
    bpy.ops.festivity_flow.add_sway()
    for bone in chain:
        bone.festivity_flow_sw_amplitude = args.amplitude
        bone.festivity_flow_sw_frequency = args.waves / seconds
        bone.festivity_flow_sw_delay = args.delay
    bpy.context.view_layer.update()
    bpy.ops.festivity_flow.bake_sway(sep_action=True)

    baked = rig.animation_data.action
    baked.name = f"{action.name}_sway"
    bpy.ops.export_scene.gltf(
        filepath=str(args.output.resolve()),
        export_format="GLB",
        export_animation_mode="ACTIVE_ACTIONS",
    )
    print(f"OK {args.output}: {len(chain)} ossa, {args.waves} onde in {seconds:.2f} s")


if __name__ == "__main__":
    main()
