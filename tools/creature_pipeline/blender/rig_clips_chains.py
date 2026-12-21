"""Clip di gioco per uno scheletro a catene fatto con rig_chains.py (Orochi: otto colli e otto code).

Stesse sei azioni del CreatureAnimator (PR 292) e stesso schema di rig_clips_quadruped.py: Idle, Walk, Run in loop e
sul posto, Attack, Hit, Yield una volta sola. Le catene si trovano dai nomi: neck_<n>_NN (+ neck_<n>_head),
tail_<n>_NN, corpo hips / spine_NN / chest. Rollio uniforme: X positivo porta la punta in avanti o in basso,
Z piega di lato. Ogni catena ha una fase diversa, così i colli non si muovono all'unisono.

- Idle: colli che ondeggiano lenti, code che si muovono appena.
- Walk / Run: onda laterale lungo le code (il corpo striscia), colli che oscillano, corpo che rolla.
- Attack: i colli più avanti (muso con y minore) si ritraggono e scattano in avanti a mordere.
- Hit: tutti i colli rinculano e tornano.
- Yield: i colli si afflosciano fino a terra, le teste giù, il corpo si abbassa.

Uso:
  blender -b rigged.blend -P rig_clips_chains.py -- --out con_clip.blend [--glb-out rigged.glb] [--attackers 3]
"""
import math
import os
import re
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rig_clips_quadruped import FPS, Clip, height  # noqa: E402


def chains(arm, kind):
    out = {}
    for pb in arm.pose.bones:
        m = re.match(rf"({kind}_\d+)_(\d+|head)$", pb.name)
        if m:
            out.setdefault(m.group(1), []).append(pb.name)
    for k in out:
        out[k].sort(key=lambda n: (n.endswith("head"), n))
    return dict(sorted(out.items()))


def wave(n, t, amp, phase, lag=0.12):
    """Rotazioni di un'onda che corre lungo una catena di n ossa."""
    return [amp * math.sin(2 * math.pi * (t - lag * i) + phase) for i in range(n)]


def loop_clip(arm, name, frames, necks, tails, neck_amp, tail_amp, roll, bob, H, steps=12):
    c = Clip(arm, name, frames, True)
    for s in range(steps + 1):
        t = s / steps
        v = {}
        for k, (cn, bones) in enumerate(necks.items()):
            ph = k * 0.8
            xs = wave(len(bones), t, neck_amp, ph, 0.08)
            zs = wave(len(bones), t, neck_amp * 0.6, ph + 1.3, 0.08)
            for b, x, z in zip(bones, xs, zs):
                v[b] = (x, 0, z)
        for k, (cn, bones) in enumerate(tails.items()):
            zs = wave(len(bones), t, tail_amp, k * 0.7, 0.15)
            for b, z in zip(bones, zs):
                v[b] = (0, 0, z)
        if "hips" in arm.pose.bones:
            v["hips"] = (0, roll * math.sin(2 * math.pi * t), 0)
            v["hips@loc"] = (0, 0, bob * H * math.sin(4 * math.pi * t))
        c.key(1 + round(t * frames), v)
    return c


def front_necks(arm, necks, count):
    def snout_y(bones):
        b = arm.data.bones[bones[-1]]
        return (arm.matrix_world @ b.tail_local).y
    return sorted(necks, key=lambda k: snout_y(necks[k]))[:count]


def pose_necks(necks, sel, base, mid, head):
    v = {}
    for cn in sel:
        bones = necks[cn]
        for i, b in enumerate(bones):
            if b.endswith("head"):
                v[b] = (head, 0, 0)
            else:
                v[b] = (base if i < 2 else mid, 0, 0)
    return v


def attack(arm, necks, count):
    sel = front_necks(arm, necks, count)
    c = Clip(arm, "Attack", 36, False)
    c.key(1, {})
    c.key(10, pose_necks(necks, sel, -12, -8, -18))
    c.key(16, pose_necks(necks, sel, 14, 10, 12))
    c.key(20, pose_necks(necks, sel, 16, 12, 14))
    c.key(36, {})
    return c, sel


def hit(arm, necks, H):
    c = Clip(arm, "Hit", 15, False)
    c.key(1, {})
    v = pose_necks(necks, list(necks), -6, -4, -10)
    v["hips@loc"] = (0, 0.02 * H, 0)
    c.key(5, v)
    c.key(15, {})
    return c


def yield_(arm, necks, tails, H):
    c = Clip(arm, "Yield", 45, False)
    c.key(1, {})
    v = pose_necks(necks, list(necks), 10, 12, 25)
    for k, (cn, bones) in enumerate(tails.items()):
        for b in bones:
            v[b] = (0, 0, 3 if k % 2 else -3)
    v["hips@loc"] = (0, 0, -0.04 * H)
    c.key(30, v)
    c.key(45, v)
    return c


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--glb-out")
    p.add_argument("--attackers", type=int, default=3)
    a = p.parse_args(argv)
    bpy.context.scene.render.fps = FPS
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    necks, tails, H = chains(arm, "neck"), chains(arm, "tail"), height(arm)
    att, sel = attack(arm, necks, a.attackers)
    clips = [
        loop_clip(arm, "Idle", 90, necks, tails, 3.0, 2.0, 0.5, 0.004, H),
        loop_clip(arm, "Walk", 48, necks, tails, 4.0, 9.0, 1.5, 0.008, H),
        loop_clip(arm, "Run", 28, necks, tails, 6.0, 14.0, 2.5, 0.012, H),
        att, hit(arm, necks, H), yield_(arm, necks, tails, H),
    ]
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
    print("CLIPS", [(c.action.name, c.frames, c.loop) for c in clips], "attaccano", sel)


if __name__ == "__main__":
    main()
