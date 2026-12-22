"""Clip di gioco per uno scheletro da quattro zampe fatto con rig_quadruped.py.

Crea sei azioni con i nomi che usa il CreatureAnimator di Godot (PR 292): Idle, Walk, Run in loop e sul posto
(nessun avanzamento della radice), Attack, Hit, Yield una volta sola. I movimenti sono curve scritte a mano sulle
rotazioni delle ossa (rollio uniforme: X positivo porta la punta in basso o indietro), con l'abbassamento del corpo
sulla posizione di `hips`. Le ampiezze si regolano nella sezione [clips] del toml dello scheletro.

Uso:
  blender -b rigged.blend -P rig_clips_quadruped.py -- [--config creatura_rig.toml] --out con_clip.blend \
      [--glb-out creatura_rigged.glb] [--frames-out cartella]
"""
import math
import os
import sys
import tomllib

import bpy
from mathutils import Vector

FPS = 30
DEFAULTS = {
    "walk_frames": 32, "run_frames": 20, "idle_frames": 60,
    "leg_swing": 22.0, "leg_lift": 35.0, "run_swing": 34.0, "run_lift": 55.0,
    "neck_bob": 4.0, "tail_sway": 10.0, "body_bob": 0.02, "spine_flex": 6.0,
    "attack": "head",  # head: morso o cornata col collo; charge: carica a testa bassa
}


def legs(arm):
    out = []
    for limb in ("front", "hind"):
        for sfx in (".L", ".R"):
            if f"{limb}_upper{sfx}" in arm.pose.bones:
                out.append((limb, sfx))
    return out


def chain(arm, prefix):
    names = sorted(b.name for b in arm.pose.bones if b.name.startswith(prefix))
    return [arm.pose.bones[n] for n in names]


class Clip:
    def __init__(self, arm, name, frames, loop):
        self.arm, self.frames, self.loop = arm, frames, loop
        self.action = bpy.data.actions.new(name)
        self.action.use_fake_user = True
        arm.animation_data_create()
        arm.animation_data.action = self.action
        for pb in arm.pose.bones:
            pb.rotation_mode = "XYZ"

    def key(self, frame, values):
        """values: {osso: (x, y, z) gradi} oppure {"hips@loc": (x, y, z) in frazione dell'altezza}."""
        arm = self.arm
        for pb in arm.pose.bones:
            pb.rotation_euler = (0, 0, 0)
            pb.location = (0, 0, 0)
        for name, v in values.items():
            if name.endswith("@loc"):
                pb = arm.pose.bones[name[:-4]]
                # spostamento dato nel mondo, convertito negli assi a riposo dell'osso
                pb.location = pb.bone.matrix_local.to_3x3().inverted() @ Vector(v)
                pb.keyframe_insert("location", frame=frame)
                continue
            if name in arm.pose.bones:
                pb = arm.pose.bones[name]
                pb.rotation_euler = tuple(math.radians(a) for a in v)
        for pb in arm.pose.bones:
            pb.keyframe_insert("rotation_euler", frame=frame)
        if "hips@loc" not in values:
            arm.pose.bones["hips"].keyframe_insert("location", frame=frame)


def height(arm):
    zs = [b.head_local.z for b in arm.data.bones] + [b.tail_local.z for b in arm.data.bones]
    return max(zs) - min(zs)


def gait(arm, cfg, name, frames, swing, lift, phases, spine_flex, bob):
    c = Clip(arm, name, frames + 1, True)
    H = height(arm)
    necks = chain(arm, "neck_")
    tails = chain(arm, "tail_")
    for f in range(0, frames + 1, 2):
        t = f / frames
        v = {}
        for (limb, sfx) in legs(arm):
            ph = 2 * math.pi * (t + phases[limb + sfx])
            s = math.sin(ph)
            # zampa: avanti (negativo) e indietro; nella fase di volo il ginocchio e il piede si piegano
            swing_phase = max(0.0, math.cos(ph))
            up = -swing * s
            if limb == "front":
                v[f"front_upper{sfx}"] = (up, 0, 0)
                v[f"front_lower{sfx}"] = (lift * 0.3 * swing_phase, 0, 0)
                v[f"front_foot{sfx}"] = (lift * swing_phase, 0, 0)
                v[f"front_toe{sfx}"] = (-lift * 0.4 * swing_phase, 0, 0)
            else:
                v[f"hind_upper{sfx}"] = (up, 0, 0)
                v[f"hind_lower{sfx}"] = (-lift * 0.5 * swing_phase, 0, 0)
                v[f"hind_foot{sfx}"] = (lift * 0.6 * swing_phase, 0, 0)
                v[f"hind_toe{sfx}"] = (-lift * 0.3 * swing_phase, 0, 0)
        two = math.sin(4 * math.pi * t)
        v["hips@loc"] = (0, 0, -bob * H * (0.5 + 0.5 * two))
        v["hips"] = (spine_flex * 0.5 * math.sin(2 * math.pi * t), 0, 0)
        if "spine_01" in arm.pose.bones:
            v["spine_01"] = (-spine_flex * math.sin(2 * math.pi * t), 0, 0)
        for i, pb in enumerate(necks):
            v[pb.name] = (cfg["neck_bob"] * math.sin(4 * math.pi * t + i * 0.6), 0, 0)
        for i, pb in enumerate(tails):
            v[pb.name] = (0, 0, cfg["tail_sway"] * math.sin(2 * math.pi * t - i * 0.7))
        c.key(f, v)
    return c


def idle(arm, cfg):
    n = cfg["idle_frames"]
    c = Clip(arm, "Idle", n + 1, True)
    tails = chain(arm, "tail_")
    for f in range(0, n + 1, 4):
        t = f / n
        b = math.sin(2 * math.pi * t)
        v = {"chest": (1.5 * b, 0, 0), "neck_01": (-2 * b, 0, 0), "head": (2.5 * math.sin(2 * math.pi * t + 1), 0, 3 * math.sin(2 * math.pi * t * 0.5 * 2))}
        for i, pb in enumerate(tails):
            v[pb.name] = (0, 0, 0.6 * cfg["tail_sway"] * math.sin(2 * math.pi * t - i * 0.6))
        c.key(f, v)
    return c


def once(arm, name, keys):
    last = max(k for k, _ in keys)
    c = Clip(arm, name, last + 1, False)
    for f, v in keys:
        c.key(f, v)
    return c


def attack(arm, cfg):
    H = height(arm)
    if cfg["attack"] == "charge":
        # carica: testa bassa, spinta delle zampe posteriori, colpo con le corna
        return once(arm, "Attack", [
            (0, {}),
            (8, {"neck_01": (25, 0, 0), "head": (20, 0, 0), "hips@loc": (0, 0, -0.05 * H),
                 "hind_upper.L": (15, 0, 0), "hind_upper.R": (15, 0, 0), "front_upper.L": (10, 0, 0), "front_upper.R": (10, 0, 0)}),
            (14, {"neck_01": (35, 0, 0), "head": (-15, 0, 0), "chest": (-6, 0, 0),
                  "front_upper.L": (-25, 0, 0), "front_upper.R": (-20, 0, 0), "hind_upper.L": (25, 0, 0), "hind_upper.R": (25, 0, 0)}),
            (18, {"neck_01": (20, 0, 0), "head": (-30, 0, 0), "front_upper.L": (-15, 0, 0), "front_upper.R": (-10, 0, 0)}),
            (32, {}),
        ])
    # morso: il collo si ritrae, poi scatta in avanti e in basso
    return once(arm, "Attack", [
        (0, {}),
        (9, {"neck_01": (-25, 0, 0), "neck_02": (-15, 0, 0), "head": (-20, 0, 0), "chest": (-4, 0, 0),
             "hips@loc": (0, 0, -0.03 * H)}),
        (14, {"neck_01": (35, 0, 0), "neck_02": (20, 0, 0), "head": (25, 0, 0), "chest": (5, 0, 0),
              "front_upper.L": (-15, 0, 0), "front_upper.R": (-10, 0, 0)}),
        (18, {"neck_01": (30, 0, 0), "neck_02": (15, 0, 0), "head": (15, 0, 0)}),
        (30, {}),
    ])


def hit(arm, cfg):
    return once(arm, "Hit", [
        (0, {}),
        (3, {"chest": (0, 0, 10), "spine_01": (0, 0, 6), "neck_01": (-15, 0, -12), "head": (-10, 0, -10),
             "tail_01": (0, 0, -15), "front_upper.L": (8, 0, 0), "front_upper.R": (8, 0, 0)}),
        (7, {"chest": (0, 0, 5), "neck_01": (-8, 0, -6), "head": (-4, 0, -4)}),
        (15, {}),
    ])


def yield_(arm, cfg):
    H = height(arm)
    down = {"hips@loc": (0, 0, -0.30 * H),
            "front_upper.L": (-15, 0, 0), "front_upper.R": (-15, 0, 0),
            "front_lower.L": (110, 0, 0), "front_lower.R": (110, 0, 0),
            "front_foot.L": (30, 0, 0), "front_foot.R": (30, 0, 0),
            "hind_upper.L": (35, 0, 0), "hind_upper.R": (35, 0, 0),
            "hind_lower.L": (-110, 0, 0), "hind_lower.R": (-110, 0, 0),
            "hind_foot.L": (140, 0, 0), "hind_foot.R": (140, 0, 0),
            "neck_01": (25, 0, 0), "neck_02": (15, 0, 0), "head": (15, 0, 0),
            "tail_02": (0, 0, 20), "tail_03": (0, 0, 20)}
    half = {k: tuple(a * 0.5 for a in v) for k, v in down.items()}
    return once(arm, "Yield", [(0, {}), (14, half), (30, down), (40, down)])


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--config")
    p.add_argument("--out", required=True)
    p.add_argument("--glb-out")
    a = p.parse_args(argv)
    cfg = dict(DEFAULTS)
    if a.config:
        with open(a.config, "rb") as fh:
            cfg.update(tomllib.load(fh).get("clips", {}))
    bpy.context.scene.render.fps = FPS
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    walk_ph = {"hind.L": 0.0, "front.L": 0.25, "hind.R": 0.5, "front.R": 0.75}
    run_ph = {"front.L": 0.0, "front.R": 0.1, "hind.L": 0.5, "hind.R": 0.6}
    clips = [
        idle(arm, cfg),
        gait(arm, cfg, "Walk", cfg["walk_frames"], cfg["leg_swing"], cfg["leg_lift"], walk_ph,
             cfg["spine_flex"] * 0.3, cfg["body_bob"]),
        gait(arm, cfg, "Run", cfg["run_frames"], cfg["run_swing"], cfg["run_lift"], run_ph,
             cfg["spine_flex"], cfg["body_bob"] * 1.8),
        attack(arm, cfg), hit(arm, cfg), yield_(arm, cfg),
    ]
    # ogni azione in una traccia NLA, così l'esportatore glTF le scrive tutte con il loro nome
    ad = arm.animation_data
    for c in clips:
        tr = ad.nla_tracks.new()
        tr.name = c.action.name
        st = tr.strips.new(c.action.name, 1, c.action)
        st.name = c.action.name
        tr.mute = True
    ad.action = None
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
    if a.glb_out:
        bpy.ops.export_scene.gltf(filepath=a.glb_out, export_format="GLB", export_skins=True,
                                  export_animations=True, export_animation_mode="ACTIONS",
                                  export_force_sampling=True, export_frame_step=1)
    print("CLIPS", [(c.action.name, c.frames, c.loop) for c in clips])


if __name__ == "__main__":
    main()
