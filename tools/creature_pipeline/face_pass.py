"""Passata occhi, dopo creature_pipeline.py: bulbi oculari separati, contorno sottile sul viso, export con gli occhi.

La pipeline fa gia' testa con piu' texel (head_density), bake 4096 con AO, LOD1 e LOD2. Qui:
  1. blender/face_eyes.py sulla .blend finale: occhi <id>_Occhio_L/_R con iride dipinta (--iris, il colore della scheda),
     pupilla, riflesso e palpebra; gruppo "Contorno_spessore" (contorno a 0,3 dello spessore sul viso);
  2. export Godot di LOD0, LOD1, LOD2, ciascuno con i due occhi; check_export e QA del corpo.
Gli occhi si trovano da soli per tinta (--eye-hue h0,h1) o si danno a mano (--eyes "x,z;x,z", metri, vista frontale).

Uso: uv run -p 3.12 python tools/creature_pipeline/face_pass.py <toml> --iris "#4E9A3A" (--eye-hue 0.2,0.45 | --eyes "x,z;x,z")
       [--eye-sat 0.45] [--eye-val 0.4] [--eye-r 0.02] [--eye-depth 0.45]
"""
import argparse, json, os, subprocess, sys, tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; SK = ROOT / ".claude" / "skills"
RUN = SK / "blender-core" / "scripts" / "run_in_blender.py"; EXE = os.environ.get("BLENDER_EXE", "blender")
DEF = {"head_frac": 0.2, "head_axis": "z", "lod_ratios": [0.5, 0.2], "target_tris": 90000}

ap = argparse.ArgumentParser(); ap.add_argument("toml"); ap.add_argument("--iris", required=True)
ap.add_argument("--eye-hue"); ap.add_argument("--eye-sat", default="0.35"); ap.add_argument("--eye-val", default="0.3")
ap.add_argument("--eyes"); ap.add_argument("--eye-r")
ap.add_argument("--eye-depth", help="quanto il bulbo affonda nel viso, in raggi (default 0,45; occhi in orbite profonde ~0,75)")
a = ap.parse_args()
cfg = dict(DEF); cfg.update(tomllib.load(open(a.toml, "rb"))); ID, NAME = cfg["id"], cfg["name"]
out = ROOT / "assets" / "art" / "creatures" / ID; final = out / f"{ID}.blend"; work = out / "_volto"; work.mkdir(exist_ok=True)
rep = {}

def run(step, cmd):
    print(f"[{ID}] {step} ...", flush=True)
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")
    (work / f"{step}.log").write_text(p.stdout + "\n" + p.stderr, encoding="utf-8")
    res = None
    for l in p.stdout.splitlines()[::-1]:                     # i nostri script stampano "RESULT {...}", le skill solo il JSON
        l = l[7:] if l.startswith("RESULT ") else l
        if l.startswith("{"):
            try: res = json.loads(l); break
            except ValueError: pass
    if res is None or (p.returncode != 0 and step != "qa"): raise SystemExit(f"{step} fallito, vedi {work / (step + '.log')}")
    rep[step] = res; return res

def skill(step, tool, args): return run(step, [sys.executable, RUN, "--blend", final, SK / tool, "--"] + args)

eyes = [f"--eyes={a.eyes}"] if a.eyes else ["--eye-hue", a.eye_hue, "--eye-sat", a.eye_sat, "--eye-val", a.eye_val]
run("occhi", [EXE, "-b", final, "--python-exit-code", "1", "--python", HERE / "blender" / "face_eyes.py", "--", ID, "--name", NAME,
              "--iris", a.iris] + eyes + (["--eye-r", a.eye_r] if a.eye_r else []) + (["--eye-depth", a.eye_depth] if a.eye_depth else []) +
    ["--head-frac", cfg["head_frac"], "--head-axis", cfg["head_axis"], "--tex-dir", out / "textures", "--save", final])
E = [f"{ID}_Occhio_L", f"{ID}_Occhio_R"]
for i, body in enumerate([ID] + [f"{ID}_LOD{k + 1}" for k in range(len(cfg["lod_ratios"]))]):
    glb = out / (f"{ID}.glb" if i == 0 else f"{body}.glb")
    skill(f"export_{i}", "blender-export-pipelines/scripts/export_asset.py", ["--preset", "godot", "--objects", body] + E + ["--out", glb])
    skill(f"check_{i}", "blender-export-pipelines/scripts/check_export.py", ["--file", glb, "--names", body] + E + ["--max-materials", 2])
skill("qa", "blender-asset-qa/scripts/qa_check.py", ["--objects", ID, "--profile", "game", "--max-tris", int(cfg["target_tris"] * 1.05)])
(work / "face_pass_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print(json.dumps({"id": ID, "occhi": rep["occhi"], "check": [rep[f"check_{i}"].get("pass") for i in range(len(cfg["lod_ratios"]) + 1)],
                  "tris": [rep[f"check_{i}"].get("imported", {}).get("tris") for i in range(len(cfg["lod_ratios"]) + 1)],
                  "qa_pass": rep["qa"].get("pass"), "qa_errors": rep["qa"].get("errors")}, ensure_ascii=False))
