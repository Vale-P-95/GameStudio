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
    "tired_idle_frames": 96, "tired_walk_frames": 46, "tired_breaths": 4,
    "droop": 1.0,  # quanto si accascia: 1 = hodag
    "flank": 0.11,  # quanto si gonfiano i fianchi a ogni respiro (frazione)
    "sway": 11.0,  # dondolio della testa, gradi
}


def breath(t, count):
    """-1 fuori il fiato, 1 polmoni pieni: l'inspiro è più rapido dell'espiro."""
    phase = 2 * math.pi * t * count
    return math.sin(phase + 0.5 * math.sin(phase))


def pulse(t, start, length):
    """0 fuori dalla finestra, una campana morbida (0-1-0) dentro."""
    x = ((t - start) % 1.0) / length
    return math.sin(math.pi * x) ** 2 if x < 1.0 else 0.0


def droop(cfg, height, b, buckle=(0.0, 0.0), sway=0.0):
    """Scostamenti dalla posa di riposo per il fiato b. X positivo porta la punta in basso o indietro.

    buckle: quanto cede ora la zampa anteriore sinistra e la destra (0-1). sway: dondolio della testa (-1..1).
    """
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
    for sfx, w in zip((".L", ".R"), buckle):
        pose = add(pose, {f"front_upper{sfx}": (-13 * w, 0, 0), f"front_lower{sfx}": (30 * w, 0, 0),
                          f"front_foot{sfx}": (-17 * w, 0, 0)})
    dip = buckle[0] + buckle[1]
    lean = buckle[0] - buckle[1]  # il petto pende dalla parte che cede
    swing = cfg["sway"] * sway
    pose = add(pose, {"chest": (4 * dip, 7 * lean, 0), "neck_01": (6 * dip, 0, swing * 0.5),
                      "neck_02": (3 * dip, 0, swing * 0.4), "head": (4 * dip, swing * 0.5, swing * 0.3)})
    pose = {name: tuple(a * k for a in v) for name, v in pose.items()}
    pose["hips@loc"] = (0, 0, (-0.05 + 0.022 * b - 0.035 * dip) * height * k)
    return pose


def add(values, offsets):
    out = dict(values)
    for name, v in offsets.items():
        out[name] = tuple(a + b for a, b in zip(out.get(name, (0, 0, 0)), v))
    return out


class Tired(quad.Clip):
    """Una Clip che somma l'accasciamento a ogni chiave: respiro, fianchi, zampe che cedono, testa che dondola."""

    cfg = DEFAULTS
    breaths = 1
    buckles = ((0.55, 0.3), None)  # (inizio, durata) nel ciclo, zampa sinistra e destra

    def key(self, frame, values):
        t = frame / (self.frames - 1)
        h = quad.height(self.arm)
        b = breath(t, self.breaths)
        buckle = tuple(pulse(t, *window) if window else 0.0 for window in self.buckles)
        super().key(frame, add(values, droop(self.cfg, h, b, buckle, math.sin(2 * math.pi * t))))
        self.flanks(frame, max(0.0, b) * self.cfg["flank"] * self.cfg["droop"])

    def flanks(self, frame, swell):
        """Gonfia la cassa toracica (spine_02) e toglie il gonfiore dal petto, così zampe e collo non crescono."""
        side, up = 1.0 + swell, 1.0 + swell * 0.55
        for name, scale in (("spine_02", (side, 1.0, up)), ("chest", (1.0 / side, 1.0, 1.0 / up))):
            bone = self.arm.pose.bones[name]
            bone.scale = scale
            bone.keyframe_insert("scale", frame=frame)


def tired_idle(arm, cfg):
    n = cfg["tired_idle_frames"]
    Tired.breaths = cfg["tired_breaths"]
    Tired.buckles = ((0.55, 0.3), None)
    c = Tired(arm, "TiredIdle", n + 1, True)
    tails = quad.chain(arm, "tail_")
    for f in range(0, n + 1, 2):
        t = f / n
        v = {}
        for i, pb in enumerate(tails[2:]):
            v[pb.name] = (0, 0, 4 * math.sin(2 * math.pi * t - i * 0.6))
        c.key(f, v)
    return c


def tired_walk(arm, cfg):
    walk_ph = {"hind.L": 0.0, "front.L": 0.25, "hind.R": 0.5, "front.R": 0.75}
    Tired.breaths = 2
    Tired.buckles = ((0.2, 0.22), (0.7, 0.22))  # ogni anteriore cede mentre regge il peso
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
