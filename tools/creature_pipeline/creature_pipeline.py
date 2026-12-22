#!/usr/bin/env python3
"""Pipeline a comando unico: da GLB grezzi (Hunyuan 3D v3 da Higgsfield) a creature pronte per Godot.

Uso:
  uv run python tools/creature_pipeline/creature_pipeline.py <cartella_input> [--out <cartella>] [--jobs 2]
      [--only id1 id2] [--no-gpu] [--keep-work]

Input: per ogni creatura un file <id>.toml con la configurazione e il GLB grezzo accanto (campo glb, default <id>.glb).
Esempio di configurazione: tools/creature_pipeline/examples/bonnacon/bonnacon.toml.
Output (default assets/art/creatures/<id>/), per creatura:
  <id>.blend (low poly e materiale), <id>.glb (preset Godot), textures/T_<Nome>_{N,BC,R}.png,
  review/<id>_{clay,color}_{34,laterale}.png, pipeline_log.txt, pipeline_report.json.
Riepilogo finale in <out_root>/creature_pipeline_summary.{json,md}.

Passi (headless, uno o piu' processi Blender per passo):
  1 prep.py                      import, saldatura, pezzo unico, testa a -Y, scala al garrese, colore per vertice
  2 ritocchi (facoltativi)       script della creatura, con la mesh high rinominata come lo script si aspetta
  3 decimate.py                  low poly al budget (Decimate collasso)
  4 skill blender-retopology-uv  uv_pack (smart, margine 8 px)
  5 skill blender-texture-baking bake_maps: normal, basecolor, roughness dall'high (GPU a un solo job per volta)
  6 skill blender-pbr-materials  build_pbr_material dalle texture cotte
  7 finalize.py                  file di consegna, percorsi relativi
  8 skill blender-asset-qa       qa_check, profilo game
  9 skill blender-export-pipelines export_asset --preset godot e check_export
 10 review_render.py             render di controllo con la luce standard

Parallelo: --jobs N creature alla volta (default 2, consigliato 2-3 con 16 GB di RAM). Il bake usa la GPU
(GTX 1660, 6 GB) per un solo job alla volta; gli altri cuociono sulla CPU invece di aspettare.
Serve Blender 5.x: il percorso si prende da BLENDER_EXE o dal runner della skill blender-core.
"""
import argparse, json, os, shutil, subprocess, sys, threading, time, tomllib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SKILLS = REPO / ".claude" / "skills"
RUNNER = SKILLS / "blender-core" / "scripts" / "run_in_blender.py"
TOOL = {
    "uv_pack": SKILLS / "blender-retopology-uv" / "scripts" / "uv_pack.py",
    "bake_maps": SKILLS / "blender-texture-baking" / "scripts" / "bake_maps.py",
    "build_pbr_material": SKILLS / "blender-pbr-materials" / "scripts" / "build_pbr_material.py",
    "qa_check": SKILLS / "blender-asset-qa" / "scripts" / "qa_check.py",
    "export_asset": SKILLS / "blender-export-pipelines" / "scripts" / "export_asset.py",
    "check_export": SKILLS / "blender-export-pipelines" / "scripts" / "check_export.py",
    "make_lods": SKILLS / "blender-game-optimization" / "scripts" / "make_lods.py",
}
# standard del 21/12/2026 (Valerio: piu' dettaglio): ~90k triangoli a LOD0 per una creatura di taglia umana, texture
# 4096 con la testa a 3,5 volte i texel del corpo, AO cotta dalla high, LOD1 al 50% e LOD2 al 20%
DEFAULTS = {"height_mode": "withers", "facing": "auto", "target_tris": 90000, "bake_res": 4096,
            "bake_samples": 8, "bake_extrusion": None, "min_part_ratio": 0.002, "touchups": [], "review_width": 1200,
            "head_density": 3.5, "head_frac": 0.2, "head_axis": "z", "lod_ratios": [0.5, 0.2],
            "uv_tool": "xatlas"}                              # "smart" sovrappone facce sulle mesh ridotte (docs/ERRORI.md, E-29)
GPU = threading.Lock()
PRINT = threading.Lock()


def blender_exe():
    if os.environ.get("BLENDER_EXE"):
        return os.environ["BLENDER_EXE"]
    r = subprocess.run([sys.executable, str(RUNNER), "--which"], capture_output=True, text=True)
    exe = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    if not exe or not Path(exe).exists():
        sys.exit("Blender non trovato: imposta BLENDER_EXE")
    return exe


def say(msg):
    with PRINT:
        print(time.strftime("%H:%M:%S"), msg, flush=True)


class Creature:
    def __init__(self, cfg_path, out_root, keep_work, use_gpu, exe):
        self.cfg_path = cfg_path
        cfg = dict(DEFAULTS); cfg.update(tomllib.loads(cfg_path.read_text(encoding="utf-8")))
        cfg.setdefault("id", cfg_path.stem)
        cfg.setdefault("name", cfg["id"].replace("_", " ").title().replace(" ", ""))
        cfg["glb"] = str((cfg_path.parent / cfg.get("glb", cfg["id"] + ".glb")).resolve())
        for k in ("height_m",):
            if k not in cfg:
                raise ValueError(f"{cfg_path.name}: manca '{k}'")
        self.cfg, self.id = cfg, cfg["id"]
        self.out = (out_root / self.id).resolve()
        self.work = self.out / "_work"
        self.keep_work, self.use_gpu, self.exe = keep_work, use_gpu, exe
        self.report = {"id": self.id, "steps": {}, "ok": False}
        self.log = None

    # --- esecuzione dei processi -------------------------------------------------------------------
    def _run(self, step, cmd):
        t0 = time.time()
        self.log.write(f"\n===== {step} =====\n{' '.join(map(str, cmd))}\n"); self.log.flush()
        p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.log.write(p.stdout); self.log.write(p.stderr); self.log.flush()
        res = None
        for line in p.stdout.splitlines()[::-1]:          # i nostri script: "RESULT {...}"; le skill: una riga JSON
            line = line.strip()
            if line.startswith("RESULT "):
                res = json.loads(line[7:]); break
            if line.startswith("{") and line.endswith("}"):
                try: res = json.loads(line); break
                except json.JSONDecodeError: pass
        dt = round(time.time() - t0, 1)
        ok = p.returncode == 0 and res is not None and res.get("ok", True) is not False
        self.report["steps"][step] = {"ok": ok, "seconds": dt, "result": res}
        say(f"[{self.id}] {step}: {'ok' if ok else 'ERRORE'} in {dt:.0f} s")
        if not ok:
            raise RuntimeError(f"{step} fallito (codice {p.returncode}); vedi {self.out / 'pipeline_log.txt'}")
        return res

    def ours(self, step, script, blend=None):
        cmd = [self.exe, "-b"] + ([blend] if blend else ["--factory-startup"])
        cmd += ["--python-exit-code", "1", "--python", HERE / "blender" / script, "--", self.job_file]
        return self._run(step, cmd)

    def skill(self, step, tool, blend, args, user_prefs=False):
        cmd = [sys.executable, RUNNER] + (["--user-prefs"] if user_prefs else []) + ["--blend", blend, TOOL[tool], "--"] + args
        return self._run(step, cmd)

    # --- pipeline --------------------------------------------------------------------------------
    def run(self):
        t0 = time.time()
        self.work.mkdir(parents=True, exist_ok=True)
        self.log = open(self.out / "pipeline_log.txt", "w", encoding="utf-8")
        c, w, ID = self.cfg, self.work, self.id
        job = dict(c, out_dir=str(self.out), out_blend=str(w / f"{ID}_high.blend"), low_blend=str(w / f"{ID}_low.blend"),
                   final_blend=str(self.out / f"{ID}.blend"))
        self.job_file = w / "job.json"; self.job_file.write_text(json.dumps(job, indent=1), encoding="utf-8")
        tex = self.out / "textures"
        try:
            self.ours("1_prep", "prep.py")
            high = w / f"{ID}_high.blend"
            for i, t in enumerate(c["touchups"]):
                t = {"script": t} if isinstance(t, str) else t
                script = (self.cfg_path.parent / t["script"]).resolve()
                nxt = w / f"{ID}_touch{i + 1}.blend"
                rename = t.get("object")
                expr = (f"import bpy; o=[x for x in bpy.data.objects if x.type=='MESH'][0]; o.name={rename!r}" if rename else "pass")
                self._run(f"2_ritocco_{i + 1}", [self.exe, "-b", high, "--python-exit-code", "1", "--python-expr", expr,
                                                 "--python-expr", "print('RESULT {}')",
                                                 "--python", script, "--", nxt] + list(t.get("args", [])))
                if not nxt.exists():
                    raise RuntimeError(f"il ritocco {script.name} non ha salvato {nxt}")
                high = nxt
            self.ours("3_decimate", "decimate.py", high)
            if c["uv_tool"] == "xatlas":
                self._run("4_uv", [self.exe, "-b", w / f"{ID}_low.blend", "--python-exit-code", "1", "--python",
                                   HERE / "blender" / "uv_xatlas.py", "--", ID, "--head-frac", c["head_frac"], "--head-axis",
                                   c["head_axis"], "--density", c["head_density"], "--res", c["bake_res"], "--save", w / f"{ID}_uv.blend"])
            elif c["head_density"] > 1:                   # piu' texel sulla testa (blender/face_uv.py)
                self._run("4_uv", [self.exe, "-b", w / f"{ID}_low.blend", "--python-exit-code", "1", "--python",
                                   HERE / "blender" / "face_uv.py", "--", ID, "--head-frac", c["head_frac"], "--head-axis",
                                   c["head_axis"], "--density", c["head_density"], "--res", c["bake_res"], "--save", w / f"{ID}_uv.blend"])
            else:
                self.skill("4_uv", "uv_pack", w / f"{ID}_low.blend",
                           ["--objects", ID, "--method", "smart", "--res", c["bake_res"], "--margin-px", 8, "--save", w / f"{ID}_uv.blend"])
            got_gpu = self.use_gpu and GPU.acquire(blocking=False)
            try:
                r = self.skill("5_bake", "bake_maps", w / f"{ID}_uv.blend",
                               ["--low", ID, "--high", f"{ID}_high", "--maps", "normal", "basecolor", "roughness", "ao",
                                "--res", c["bake_res"], "--samples", c["bake_samples"], "--margin-px", 8,
                                "--device", "GPU" if got_gpu else "CPU", "--out", tex, "--name", c["name"],
                                "--save", w / f"{ID}_baked.blend"]
                               + (["--extrusion", c["bake_extrusion"]] if c["bake_extrusion"] else []), user_prefs=got_gpu)
                self.report["bake_device"] = r.get("device")
                if got_gpu and r.get("device") == "CPU":
                    self.report["bake_note"] = ("GPU chiesta ma non disponibile: Blender segnala il driver NVIDIA come non adatto "
                                                "(meets_driver_requirement False); bake fatto sulla CPU. Vedi docs/tools/creature-pipeline.md, sezione 4")
            finally:
                if got_gpu: GPU.release()
            self.skill("6_materiale", "build_pbr_material", w / f"{ID}_baked.blend",
                       ["--name", f"M_{c['name']}", "--textures", tex, "--objects", ID, "--save", w / f"{ID}_mat.blend"])
            self.ours("7_finalize", "finalize.py", w / f"{ID}_mat.blend")
            final = self.out / f"{ID}.blend"
            try:
                qa = self.skill("8_qa", "qa_check", final, ["--objects", ID, "--profile", "game", "--max-tris", int(c["target_tris"] * 1.05)])
            except RuntimeError:
                qa = self.report["steps"]["8_qa"]["result"] or {}
            self.report["qa_pass"] = bool(qa.get("pass"))
            self.report["qa_errors"] = qa.get("errors", [])
            if c["lod_ratios"]:
                self.skill("8_lod", "make_lods", final, ["--objects", ID, "--mode", "collapse", "--ratios"] + list(c["lod_ratios"]) + ["--save", final])
            glb = self.out / f"{ID}.glb"
            self.skill("9_export", "export_asset", final, ["--preset", "godot", "--objects", ID, "--out", glb])
            ce = self.skill("9_check_export", "check_export", final,
                            ["--file", glb, "--source-objects", ID, "--max-tris", int(c["target_tris"] * 1.05), "--max-materials", 1])
            for i, _ in enumerate(c["lod_ratios"]):          # LOD1, LOD2: glb a parte per la distanza
                self.skill(f"9_export_lod{i + 1}", "export_asset", final,
                           ["--preset", "godot", "--objects", f"{ID}_LOD{i + 1}", "--out", self.out / f"{ID}_LOD{i + 1}.glb"])
            self.report["export_pass"] = bool(ce.get("pass"))
            self.report["tris"] = ce.get("imported", {}).get("tris")
            self.report["dimensions_m"] = ce.get("imported", {}).get("dimensions_m")
            self.ours("10_review", "review_render.py", final)
            self.report["ok"] = True
        except Exception as e:
            self.report["error"] = str(e)
            say(f"[{ID}] FERMATA: {e}")
        finally:
            self.report["seconds"] = round(time.time() - t0, 1)
            (self.out / "pipeline_report.json").write_text(json.dumps(self.report, indent=1), encoding="utf-8")
            self.log.close()
            if self.report["ok"] and not self.keep_work:
                shutil.rmtree(self.work, ignore_errors=True)
        return self.report


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("input", type=Path, help="cartella con <id>.toml e i GLB grezzi")
    ap.add_argument("--out", type=Path, default=REPO / "assets" / "art" / "creatures")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--no-gpu", action="store_true", help="bake solo su CPU")
    ap.add_argument("--keep-work", action="store_true", help="tiene i .blend intermedi in <id>/_work")
    a = ap.parse_args()
    exe = blender_exe()
    cfgs = sorted(a.input.glob("*.toml"))
    if a.only:
        cfgs = [p for p in cfgs if p.stem in a.only]
    if not cfgs:
        sys.exit(f"nessun file .toml in {a.input}")
    creatures = [Creature(p, a.out, a.keep_work, not a.no_gpu, exe) for p in cfgs]
    say(f"{len(creatures)} creature, {a.jobs} in parallelo, Blender: {exe}")
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        reports = [f.result() for f in as_completed([ex.submit(cr.run) for cr in creatures])]
    reports.sort(key=lambda r: r["id"])
    total = round(time.time() - t0, 1)
    a.out.mkdir(parents=True, exist_ok=True)
    summary = {"total_seconds": total, "jobs": a.jobs, "creatures": reports}
    (a.out / "creature_pipeline_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    lines = ["| Creatura | Esito | Tempo | Triangoli | QA | Export | Bake | Errore |", "|---|---|---|---|---|---|---|---|"]
    for r in reports:
        lines.append(f"| {r['id']} | {'ok' if r['ok'] else 'FERMATA'} | {r['seconds'] / 60:.1f} min | {r.get('tris', '-')} | "
                     f"{'PASS' if r.get('qa_pass') else 'FAIL' if 'qa_pass' in r else '-'} | "
                     f"{'PASS' if r.get('export_pass') else '-'} | {r.get('bake_device', '-')} | {r.get('error', '')} |")
    lines.append(f"\nTempo totale: {total / 60:.1f} min con {a.jobs} job in parallelo.")
    (a.out / "creature_pipeline_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    sys.exit(0 if all(r["ok"] for r in reports) else 1)


if __name__ == "__main__":
    main()
