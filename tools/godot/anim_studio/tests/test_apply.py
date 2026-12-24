"""Test delle correzioni: regole (numpy) e parità tra Python e Godot.

python tools/godot/anim_studio/tests/test_apply.py [clip.glb nome_clip]
La parità con il pannello si prova se la variabile GODOT indica l'eseguibile (o `godot` è nel PATH).
"""
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PANEL = os.path.dirname(HERE)
sys.path.insert(1, PANEL)
import apply_corrections as ac  # noqa: E402


def fixture(path: str) -> None:
    """GLB minimo: tre ossa in catena, clip "prova" di 31 fotogrammi."""
    t = (np.arange(31) / 30).astype("<f4")
    half = np.linspace(0, 0.6, 31)
    rot = np.stack([np.sin(half), 0 * half, 0 * half, np.cos(half)], 1).astype("<f4")
    move = np.stack([0 * half, 1 + half, 0 * half], 1).astype("<f4")
    chunks = [t.tobytes(), rot.tobytes(), move.tobytes()]
    offsets = np.cumsum([0] + [len(c) for c in chunks])
    doc = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
           "nodes": [{"name": "DEF-hips", "children": [1], "translation": [0, 1, 0]},
                     {"name": "DEF-spine.001", "children": [2], "translation": [0, 0.3, 0]},
                     {"name": "DEF-spine.002", "translation": [0, 0.3, 0]}],
           "buffers": [{"byteLength": int(offsets[-1])}],
           "bufferViews": [{"buffer": 0, "byteOffset": int(o), "byteLength": len(c)} for o, c in zip(offsets, chunks)],
           "accessors": [{"bufferView": 0, "componentType": 5126, "count": 31, "type": "SCALAR", "min": [0], "max": [1]},
                         {"bufferView": 1, "componentType": 5126, "count": 31, "type": "VEC4"},
                         {"bufferView": 2, "componentType": 5126, "count": 31, "type": "VEC3"}],
           "animations": [{"name": "prova",
                           "samplers": [{"input": 0, "output": 1}, {"input": 0, "output": 2}],
                           "channels": [{"sampler": 0, "target": {"node": 1, "path": "rotation"}},
                                        {"sampler": 1, "target": {"node": 0, "path": "translation"}}]}]}
    text = json.dumps(doc).encode()
    text += b" " * (-len(text) % 4)
    blob = b"".join(chunks)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)))
        f.write(struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(blob), 0x004E4942) + blob)


def baked(path: str, name: str):
    doc, blob = ac.read_glb(path)
    anim = next(a for a in doc["animations"] if a["name"] == name)
    frames, tracks = ac.bake(doc, blob, anim)
    return frames, {(doc["nodes"][n]["name"], k): v for n, t in tracks.items() for k, v in t.items()}


def angle(a, b):
    return np.degrees(2 * np.arccos(np.clip(np.abs((a * b).sum(-1)), 0, 1)))


def test_rules(tmp: str, glb: str) -> None:
    out = os.path.join(tmp, "o.glb")
    frames, before = baked(glb, "prova")
    base = {"clip": "prova", "source_frames": frames, "warps": [], "offsets": []}
    ac.apply_glb(base, glb, out)
    n, after = baked(out, "prova")
    assert n == frames and all(np.allclose(after[k], before[k], atol=1e-5) for k in before), "identità"
    # ritmo: la posa 10 va al fotogramma 14, la 20 resta
    warp = dict(base, warps=["0:0", "10:14", "20:20", "30:30"])
    src = ac.source_frames(warp, frames)
    assert src[14] == 10 and src[20] == 20 and len(src) == 31, "ritmo"
    ac.apply_glb(warp, glb, out)
    _, after = baked(out, "prova")
    key = ("DEF-hips", "t")
    assert np.allclose(after[key][14], before[key][10], atol=1e-5)
    assert len(ac.source_frames(dict(base, warps=["30:36"]), frames)) == 37, "allungamento"
    # rotazione: piena sulla posa, zero oltre la sfumatura, anche su un osso senza traccia
    q = [0, float(np.sin(0.2)), 0, float(np.cos(0.2))]
    turn = dict(base, offsets=[{"bone": "DEF-spine.002", "frame": 15, "falloff": 4, "quat": q}])
    ac.apply_glb(turn, glb, out)
    _, after = baked(out, "prova")
    deg = angle(after[("DEF-spine.002", "r")], np.array([0, 0, 0, 1.0]))
    assert abs(deg[15] - np.degrees(0.4)) < 0.1 and deg[10] < 0.1 and 0 < deg[18] < deg[16] < deg[15], "sfumatura"
    for bad in (glb, os.path.join(ac.REPO, "assets", "x.glb")):
        try:
            ac.apply_glb(base, glb, bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"scrittura ammessa: {bad}")


def test_motion(tmp: str) -> None:
    sys.path.append(ac.REPO)
    from tools.mocap.studio.motion import Motion
    t = 31
    rest = np.array([[0, 1, 0], [0, 1.3, 0], [0, 1.6, 0]], float)
    ident = np.tile([0, 0, 0, 1.0], (t, 3, 1))
    take = Motion(30.0, ["DEF-hips", "Spine1", "Spine2"], np.array([-1, 0, 1]), rest, np.tile(rest, (t, 1, 1)),
                  ident, np.ones((t, 3)), np.zeros((t, 4), bool))
    q = [float(np.sin(np.pi / 4)), 0, 0, float(np.cos(np.pi / 4))]
    corr = {"offsets": [{"bone": "DEF-spine.001", "frame": 10, "falloff": 0, "quat": q}],
            "contacts": [{"limb": "foot_r", "from": 10, "to": 12, "value": True}],
            "hidden": [{"bone": "DEF-spine.002", "from": 10, "to": 10, "value": True}],
            "warps": ["0:0", "10:14", "30:30"], "keyposes": [0, 14, 30]}
    out = ac.apply_motion(corr, take)
    assert np.allclose(out.pos[14, 2], [0, 1.3, 0.3], atol=1e-6), out.pos[14, 2]  # il figlio segue
    assert np.allclose(out.pos[0], rest) and out.contacts[14, 1] and out.conf[14, 2] == 0
    assert list(out.keyposes) == [0, 14, 30]
    path = os.path.join(tmp, "m.npz")
    out.save(path)
    h = ac.hints(Motion.load(path))
    assert h["hidden"][0]["bone"] == "DEF-spine.002" and h["contacts"][0]["limb"] == "foot_r"


def test_parity(tmp: str, godot: str, glb: str, name: str) -> None:
    frames, tracks = baked(glb, name)
    bones = [k[0] for k in tracks if k[1] == "r"]
    bone = "DEF-upper_arm.L" if "DEF-upper_arm.L" in bones else "DEF-spine.001"
    q = np.array([0.2, -0.1, 0.15, 1.0])
    mid = frames // 2
    corr = {"format": "anim_studio.corrections", "version": 1, "clip": name, "source_frames": frames,
            "keyposes": [0, mid + 3, frames - 1], "warps": ["0:0", f"{mid}:{mid + 3}", f"{frames - 1}:{frames - 1}"],
            "offsets": [{"bone": bone, "frame": mid, "falloff": 7, "quat": list(q / np.linalg.norm(q))}]}
    cj, a, b = (os.path.join(tmp, x) for x in ("c.json", "py.glb", "gd.glb"))
    with open(cj, "w") as f:
        json.dump(corr, f)
    ac.apply_glb(corr, glb, a)
    run = subprocess.run([godot, "--headless", "--path", PANEL, "-s", "res://tests/export_cli.gd", "--", cj, glb, b],
                         capture_output=True, text=True, timeout=300)
    assert run.returncode == 0 and "GODOT_OK" in run.stdout and "SCRIPT ERROR" not in run.stderr, run.stdout + run.stderr
    na, ta = baked(a, name)
    nb, tb = baked(b, name)
    assert na == nb and ta.keys() == tb.keys(), (na, nb)
    worst_r = max(float(angle(ta[k], tb[k]).max()) for k in ta if k[1] == "r")
    worst_t = max(float(np.abs(ta[k] - tb[k]).max()) for k in ta if k[1] != "r")
    print(f"parità {name}: {nb} fotogrammi, rotazioni {worst_r:.3f}°, posizioni/scale {worst_t:.2e}")
    assert worst_r < 0.1 and worst_t < 1e-4
    print(run.stdout.strip().splitlines()[-1])


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        glb = os.path.join(tmp, "fixture.glb")
        fixture(glb)
        test_rules(tmp, glb)
        test_motion(tmp)
        print("regole Python: ok")
        godot = os.environ.get("GODOT") or shutil.which("godot")
        if not godot:
            print("parità con Godot: SALTATA (nessun eseguibile)")
            return
        test_parity(tmp, godot, glb, "prova")
        if len(sys.argv) > 2:
            test_parity(tmp, godot, os.path.abspath(sys.argv[1]), sys.argv[2])


if __name__ == "__main__":
    main()
