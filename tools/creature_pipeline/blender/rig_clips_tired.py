"""Clip di stanchezza (postura incrinata, piano del combattimento A2) per uno scheletro a quattro zampe.

Sono pose intere in loop, costruite sopra le stesse andature di rig_clips_quadruped.py: testa e collo che calano,
spalle abbassate piegando le zampe anteriori, coda bassa, respiro pesante (inspiro rapido, espiro lungo). Il gioco
le sfuma al posto di Idle, Walk e Run. Crea TiredIdle e TiredWalk e le esporta da sole (scheletro e un triangolo
legato, senza mesh né texture), così il modello della creatura non cambia. Va rieseguito per ogni creatura: le
rotazioni valgono per la posa di riposo del suo scheletro.

Uso (anche con il modulo bpy di PyPI al posto di `blender -b -P`):
  blender -b -P rig_clips_tired.py -- --rigged creatura_rigged.glb --out creatura_stanca.glb [--config rig.toml]
      [--frames-out cartella]
"""
import argparse
import math
import os
import sys
import tomllib

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig_clips_quadruped as quad  # noqa: E402

DEFAULTS = {
    "tired_idle_frames": 72, "tired_walk_frames": 46, "tired_breaths": 2,
    "droop": 1.0,  # quanto si accascia: 1 = hodag
}


def breath(t, count):
    """-1 fuori il fiato, 1 polmoni pieni: l'inspiro è più rapido dell'espiro."""
    phase = 2 * math.pi * t * count
    return math.sin(phase + 0.5 * math.sin(phase))


def droop(cfg, height, b):
    """Scostamenti dalla posa di riposo per il fiato b. X positivo porta la punta in basso o indietro."""
    k = cfg["droop"]
    pose = {
        "chest": (6 - 6 * b, 0, 0), "spine_01": (-3 - 3 * b, 0, 0),
        "neck_01": (17 - 9 * b, 0, 0), "neck_02": (7 - 4 * b, 0, 0), "head": (2 + 6 * b, 0, 0),
        "tail_01": (-10 - 2 * b, 0, 0), "tail_02": (-6, 0, 0),
    }
    for sfx in (".L", ".R"):
        pose[f"front_upper{sfx}"] = (-14 + 2 * b, 0, 0)
        pose[f"front_lower{sfx}"] = (30 - 5 * b, 0, 0)
        pose[f"front_foot{sfx}"] = (-16 + 3 * b, 0, 0)
        pose[f"hind_upper{sfx}"] = (7, 0, 0)
        pose[f"hind_lower{sfx}"] = (-14, 0, 0)
        pose[f"hind_foot{sfx}"] = (7, 0, 0)
    pose = {name: tuple(a * k for a in v) for name, v in pose.items()}
    pose["hips@loc"] = (0, 0, (-0.05 + 0.022 * b) * height * k)
    return pose


def add(values, offsets):
    out = dict(values)
    for name, v in offsets.items():
        out[name] = tuple(a + b for a, b in zip(out.get(name, (0, 0, 0)), v))
    return out


class Tired(quad.Clip):
    """Una Clip che somma l'accasciamento a ogni chiave."""

    cfg = DEFAULTS
    breaths = 1

    def key(self, frame, values):
        t = frame / (self.frames - 1)
        h = quad.height(self.arm)
        super().key(frame, add(values, droop(self.cfg, h, breath(t, self.breaths))))


def tired_idle(arm, cfg):
    n = cfg["tired_idle_frames"]
    Tired.breaths = cfg["tired_breaths"]
    c = Tired(arm, "TiredIdle", n + 1, True)
    tails = quad.chain(arm, "tail_")
    for f in range(0, n + 1, 2):
        t = f / n
        v = {"head": (0, 0, 4 * math.sin(2 * math.pi * t))}
        for i, pb in enumerate(tails[2:]):
            v[pb.name] = (0, 0, 4 * math.sin(2 * math.pi * t - i * 0.6))
        c.key(f, v)
    return c


def tired_walk(arm, cfg):
    walk_ph = {"hind.L": 0.0, "front.L": 0.25, "hind.R": 0.5, "front.R": 0.75}
    Tired.breaths = 1
    original = quad.Clip
    quad.Clip = Tired
    try:
        # passo corto e strascicato, poca spinta del collo
        return quad.gait(arm, dict(cfg, neck_bob=cfg["neck_bob"] * 1.6, tail_sway=cfg["tail_sway"] * 0.4),
                         "TiredWalk", cfg["tired_walk_frames"], cfg["leg_swing"] * 0.7,
                         cfg["leg_lift"] * 0.55, walk_ph, cfg["spine_flex"] * 0.3, cfg["body_bob"] * 1.4)
    finally:
        quad.Clip = original


def skinned_marker(arm):
    """Un triangolo minuscolo legato a `hips`: senza pelle Godot non crea lo Skeleton3D."""
    mesh = bpy.data.meshes.new("skin_marker")
    mesh.from_pydata([(0, 0, 0), (0.001, 0, 0), (0, 0.001, 0)], [], [(0, 1, 2)])
    obj = bpy.data.objects.new("skin_marker", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.vertex_groups.new(name="hips").add([0, 1, 2], 1.0, "REPLACE")
    obj.modifiers.new("rig", "ARMATURE").object = arm
    obj.parent = arm
    return obj


def render(arm, clips, folder):
    """Fotogrammi di profilo (Cycles, pochi campioni) della posa di riposo e delle due clip."""
    scene = bpy.context.scene
    h = quad.height(arm)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = h * 4.2
    cam.location = (h * 8, -h * 0.4, h * 0.6)
    cam.rotation_euler = (math.radians(90), 0, math.radians(90))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(60))
    for o in (cam, sun):
        scene.collection.objects.link(o)
    scene.camera = cam
    scene.world = bpy.data.worlds.new("w")
    scene.world.color = (0.5, 0.5, 0.5)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.render.resolution_x, scene.render.resolution_y = 640, 360
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
    shots = [("riposo", None, 0)]
    for c in clips:
        shots += [(f"{c.action.name}_{i}", c.action, int((c.frames - 1) * i / 4)) for i in range(4)]
    for name, action, frame in shots:
        if action is not None:
            arm.animation_data.action = action
            arm.animation_data.action_slot = action.slots[0]
            scene.frame_set(frame)
        scene.render.filepath = os.path.join(os.path.abspath(folder), name + ".png")
        bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--rigged", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--config")
    p.add_argument("--frames-out")
    a = p.parse_args(argv)
    cfg = dict(quad.DEFAULTS, **DEFAULTS)
    if a.config:
        with open(a.config, "rb") as fh:
            cfg.update(tomllib.load(fh).get("clips", {}))
    Tired.cfg = cfg
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = quad.FPS
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.rigged))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)
    arm.animation_data_clear()
    clips = [tired_idle(arm, cfg), tired_walk(arm, cfg)]
    if a.frames_out:
        render(arm, clips, a.frames_out)
    arm.animation_data.action = None
    for o in list(bpy.data.objects):
        if o is not arm:
            bpy.data.objects.remove(o)
    skinned_marker(arm)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(a.out), export_format="GLB", export_skins=True,
                              export_animations=True, export_animation_mode="ACTIONS",
                              export_force_sampling=True, export_frame_step=1, export_materials="NONE")
    print("CLIPS", [(c.action.name, c.frames) for c in clips])


if __name__ == "__main__":
    main()
