"""The whole studio in one command: video -> game clip, gate, report and review-panel inputs.

python -m tools.mocap.studio.pipeline clip.mp4 outdir [options]        (see README.md)

Frame numbering: clip frame i is frame i of the final .npz, of the .glb, of the hints and of the
panel pictures. Before --keys, clip frames are the reader's frames at 30 fps; after it, the panel
pictures are re-ordered through the warp. sync.json records which video frame each one comes from.

Exit code: the gate's (0 PASS, 1 FAIL, 2 INCOMPLETE), 3 when the chain itself breaks.
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .clean import gate
from .clean.__main__ import pairs
from .clean.pipeline import Options, apply_visibility, clean
from .clean.rig import Roles, angle_between, load_kp2d, to_local
from .clean.skid import parse as parse_skids
from .motion import Motion, check_target
from .retarget import body, export_glb, import_glb, load_rig, metrics, retarget
from .retarget import constraints as grips_file

REPO = Path(__file__).resolve().parents[3]
PANEL = REPO / "tools" / "godot" / "anim_studio"
SEEN = 0.5  # same threshold as Motion.hidden()
EXIT = {"PASS": 0, "FAIL": 1, "INCOMPLETE": 2}
BROKEN = 3


@dataclass
class Settings:
    """Everything the command line can say."""

    video: str
    outdir: str
    gem: str = ""  # extract.py npz, or a studio Motion made by from_gem
    mediapipe: bool = False  # ignore GEM_DIR
    character: str = "wren"
    name: str = ""
    keys: tuple = ()
    loop: bool = False
    in_place: bool = False
    feet: bool = True
    constraints: str = ""
    gait: bool = False  # walk, jog, run: wrists in line with the forearms
    body_fix: bool = True  # retarget/body.py: clothes against legs and ground
    skids: tuple = ()  # intentional skids, as clean --skid reads them (frames before --keys)
    auto_skid: bool = True


# ---- inputs ---------------------------------------------------------------------------------
def find_character(character: str) -> Path:
    """A .glb path, or the name of a character under assets/art/3d/characters/."""
    if character.lower().endswith(".glb"):
        found = Path(character).resolve()
    else:
        folder = REPO / "assets" / "art" / "3d" / "characters" / character
        base = sorted(folder.glob(f"char_{character}_v*.glb"))  # the plain body, not the weapon sets
        found = base[-1] if base else folder / f"char_{character}.glb"
    if not found.is_file():
        raise ValueError(f"personaggio non trovato: {found}")
    if found.stat().st_size < 1024:
        raise ValueError(f"{found} è un puntatore Git LFS: esegui git lfs pull")
    return found


def gem_take(path: str, video: str, out: Path) -> Path:
    """The GEM input as a studio Motion file (converted when it is a raw extract.py result)."""
    from .from_gem import load

    load(path, video).save(str(out))  # also repairs the pulse of takes made from 24 or 25 fps videos
    return out


def run_gem(video: str, work: Path) -> Path:
    """GEM-X on this machine: tools/mocap/run.py then extract.py (needs GEM_DIR, and torch)."""
    home = Path(os.environ["GEM_DIR"]).expanduser().resolve()  # config and weights are relative to it
    if not (home / "weights" / "body_video_native77.yaml").is_file():
        raise ValueError(f"GEM_DIR={home}: manca weights/body_video_native77.yaml (vedi studio/README.md)")
    if not (home / "assets" / "soma" / "SOMA_neutral.npz").is_file():
        raise ValueError(f"GEM_DIR={home}: mancano gli asset in assets/soma (vedi studio/README.md)")
    python = os.environ.get("GEM_PYTHON", "")
    if not python:  # the environment inside the GEM clone, if there is one
        inside = [home / v / b for v in (".venv", "venv") for b in ("bin/python", "Scripts/python.exe")]
        inside.append(home.parent / "venv" / "bin" / "python")
        python = next((str(p) for p in inside if p.is_file()), sys.executable)
    elif Path(python).is_file():
        python = str(Path(python).absolute())  # absolute, not resolved: a venv python is a link
    env = {**os.environ, "GEM_DIR": str(home)}
    tools = REPO / "tools" / "mocap"
    result, take = work / "gem.pt", work / "gem_grezzo.npz"
    for script, source, target in (("run.py", Path(video).resolve(), result), ("extract.py", result, take)):
        subprocess.run([python, str(tools / script), str(source), str(target)], check=True, cwd=home, env=env)
    return take


def read_video(settings: Settings, work: Path) -> Path:
    """Step 1: the reader. Merge when there is a GEM take, MediaPipe alone otherwise."""
    from .read import cli  # needs mediapipe and OpenCV, imported only when used

    out = work / "lettura.npz"
    gem = settings.gem
    if not gem and not settings.mediapipe and os.environ.get("GEM_DIR"):
        gem = str(run_gem(settings.video, work))
    with contextlib.redirect_stdout(io.StringIO()):
        if gem:
            take = gem_take(gem, settings.video, work / "gem.npz")
            cli.run_merge(str(take), settings.video, str(out))
        else:
            cli.run_video(settings.video, str(out))
    return out


def largest_turn(take: Motion) -> float:
    """Largest turn of one joint in 1/30 s, degrees (yardstick item 3)."""
    local = to_local(take)[0]
    return float(angle_between(local[1:], local[:-1]).max() * take.fps / 30) if take.frames > 1 else 0.0


def role_map(rig, take: Motion) -> dict | None:
    """Names for the cleanup and the gate; None when they already know this skeleton (Wren)."""
    try:
        Roles(take)
        return None
    except ValueError:
        pass  # another skeleton: hand over what the retargeter mapped
    found = {"pelvis": "hips", "head": "head"}
    for side, mine in (("L", "l"), ("R", "r")):
        for role in ("upper_arm", "forearm", "hand", "thigh", "shin", "foot", "toe"):
            found[f"{mine}_{role}"] = f"{role}.{side}"
        found[f"{mine}_palm"] = f"knuckle.{side}"
    out = {mine: rig.names[rig.roles[theirs]] for mine, theirs in found.items() if rig.roles.get(theirs, -1) >= 0}
    for role, chain in (("chest", rig.spine), ("neck", rig.neck)):
        if chain:
            out[role] = rig.names[chain[-1 if role == "chest" else 0]]
    return out


# ---- panel ----------------------------------------------------------------------------------
def source_rows(take: Motion, rows: int) -> np.ndarray:
    """[T] reader frame behind every clip frame (the identity unless --keys changed the rhythm)."""
    warp = take.meta.get("clean", {}).get("warp")
    source = np.round(warp).astype(int) if warp else np.arange(take.frames)
    if len(source) != take.frames:
        raise ValueError(f"warp of {len(source)} frames on a clip of {take.frames}")
    return np.clip(source, 0, rows - 1)


def panel_module():
    """apply_corrections.py of the review panel (its folder is not a package)."""
    spec = importlib.util.spec_from_file_location("anim_studio_apply", PANEL / "apply_corrections.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_panel(out: Path, take: Motion, reading: Path) -> dict:
    """pannello/: one picture, one 2D row and one hint per clip frame, sync.json and the command."""
    folder = out / "pannello"
    pictures = folder / "frames"
    if pictures.exists():
        shutil.rmtree(pictures)
    pictures.mkdir(parents=True)
    read = Motion.load(str(reading))
    stem = str(reading)[:-4]
    with np.load(stem + ".kp2d.npz", allow_pickle=False) as data:
        kp, vis, size, names = data["kp"], data["vis"], data["size"], data["names"]
    if len(kp) != read.frames:
        raise ValueError(f"2D file of {len(kp)} frames for a reading of {read.frames}")
    rows = source_rows(take, read.frames)
    for i, row in enumerate(rows):
        shutil.copyfile(Path(stem + ".frames") / f"f{row:05d}.jpg", pictures / f"f{i:05d}.jpg")
    np.savez_compressed(folder / "kp2d.npz", kp=kp[rows], vis=vis[rows], size=size, names=names)

    hints = panel_module().hints(take)
    (folder / "hints.json").write_text(json.dumps(hints), encoding="utf-8")

    offset = float(read.meta.get("video_offset_s", 0.0))
    source_fps = float(read.meta.get("source_fps", read.fps))
    times = np.asarray(read.meta.get("times", offset + np.arange(read.frames) / read.fps), float)[rows]
    sync = {"fps": take.fps, "frames": take.frames, "video_fps": source_fps, "video_offset_s": offset,
            "video_seconds": [round(float(t), 4) for t in times],
            "reading_frame": [int(r) for r in rows],
            "panel": {"video_fps": take.fps, "offset": 0.0}}
    (folder / "sync.json").write_text(json.dumps(sync), encoding="utf-8")

    command = '"${GODOT:-godot}" --path ' + shlex.quote(str(PANEL)) + " -- " + shlex.quote(f"--result={out}")
    script = folder / "apri_pannello.sh"
    script.write_text("#!/bin/sh\n" + command + "\n", encoding="utf-8")
    script.chmod(0o755)
    windows = f'if not defined GODOT set GODOT=godot\r\n"%GODOT%" --path "{PANEL}" -- "--result={out}"\r\n'
    (folder / "apri_pannello.bat").write_bytes(("@echo off\r\n" + windows).encode("utf-8"))
    return {"command": command, "offset_s": offset, "source_fps": source_fps,
            "outside_video": int(((times < -0.5 / source_fps)).sum())}


# ---- report ---------------------------------------------------------------------------------
PARTS = (("bacino, busto, collo", ("pelvis", "chest", "neck")), ("testa", ("head",)),
         ("braccio sinistro", ("l_upper_arm", "l_forearm")), ("mano sinistra", ("l_hand",)),
         ("braccio destro", ("r_upper_arm", "r_forearm")), ("mano destra", ("r_hand",)),
         ("gamba sinistra", ("l_thigh", "l_shin")), ("piede sinistro", ("l_foot", "l_toe")),
         ("gamba destra", ("r_thigh", "r_shin")), ("piede destro", ("r_foot", "r_toe")))

ITEMS = {  # gate key: (name, unit, why it can be left unmeasured)
    "1_feet_still": ("Piedi fermi nei contatti", "cm", "nessun contatto del piede di almeno due fotogrammi"),
    "2_ground": ("Piedi, mani e corpo sotto il terreno", "cm", ""),
    "3_pops": ("Scatti di un'articolazione", "°", "un solo fotogramma"),
    "4_jitter": ("Tremolio (busto e braccia)", "", "clip troppo corta"),
    "5_joints": ("Articolazioni", "fuori limite", "il controllo completo esiste solo per le ossa di Wren"),
    "6_similarity": ("Somiglianza al video", "°", "troppi pochi punti visti, o nessuna camera fissa li spiega"),
    "7_timing": ("Tempi delle pose chiave", "fotogrammi", "si misura solo con --keys"),
    "8_weight": ("Peso sui piedi da fermo", "cm", "nessun momento fermo con un piede a terra"),
    "9_grip": ("Impugnature", "cm", "la clip non ha punti di presa misurabili"),
    "10_honesty": ("Onestà sulle parti non viste", "fotogrammi-giunto", "manca un riferimento 2D con le stesse articolazioni e tutti i fotogrammi"),
}


def runs(mask: np.ndarray) -> str:
    """"3-10, 15" for the True frames of a mask."""
    edges = np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0]))
    spans = [f"{a}" if b - a == 1 else f"{a}-{b - 1}" for a, b in zip(edges[::2], edges[1::2])]
    return ", ".join(spans[:8]) + (f" e altri {len(spans) - 8} tratti" if len(spans) > 8 else "")


def guessed_parts(take: Motion, mapping: dict | None = None) -> list[tuple[str, int, str]]:
    """(body part, frames the video did not show, which frames), parts with none left out."""
    roles = Roles(take, mapping)
    out = []
    for label, wanted in PARTS:
        joints = [roles[r] for r in wanted if r in roles]
        if not joints:
            continue
        mask = (take.conf[:, joints] < SEEN).any(1)
        if mask.any():
            out.append((label, int(mask.sum()), runs(mask)))
    return out


def write_report(path: Path, facts: dict, result: dict, guessed: list) -> None:
    """report.md, in Italian."""
    words = {"PASS": "SUPERATA", "FAIL": "NON SUPERATA", "INCOMPLETE": "INCOMPLETA (niente fallisce, "
             "ma qualcosa non è stato misurato)"}
    items = result["items"]
    by = {s: [k for k, i in items.items() if i["status"] == s] for s in ("fail", "pass", "not-measurable")}
    lines = [f"# {facts['name']}: verifica {words[result['verdict']]}", "",
             f"- Video: `{facts['video']}`",
             f"- Percorso: {facts['path']}",
             f"- Personaggio: `{facts['skeleton']}`",
             f"- Clip: `{facts['glb']}` ({result['frames']} fotogrammi a 30 fps)",
             f"- Il fotogramma 0 della lettura corrisponde al secondo {facts['offset_s']:.2f} del video "
             f"({facts['source_fps']:g} fps)",
             "", "Misurato sul GLB esportato. Restano da giudicare a occhio peso, anticipo, contatto e silhouette.", ""]

    def table(title, keys):
        lines.extend([f"## {title} ({len(keys)})", ""])
        if not keys:
            lines.extend(["Nessuna voce.", ""])
            return
        lines.extend(["| Voce | Misurato | Limite | Dettaglio tecnico |", "| --- | --- | --- | --- |"])
        for key in keys:
            name, unit, _ = ITEMS[key]
            i = items[key]
            limit = "" if i["limit"] is None else f"{i['limit']} {unit}".strip()
            value = "" if i["value"] is None else f"{i['value']} {unit}".strip()
            detail = i["detail"].replace("|", "/")
            if len(detail) > 240:
                detail = detail[:240] + "... (tutto in `gate.json`)"
            lines.append(f"| {name} | {value} | {limit} | {detail} |")
        lines.append("")

    table("Non superate", by["fail"])
    table("Superate", by["pass"])
    lines.extend([f"## Non misurate ({len(by['not-measurable'])})", ""])
    for key in by["not-measurable"]:
        name, _, why = ITEMS[key]
        if items[key]["detail"].startswith("LOOK AT IT"):
            why = "da guardare a occhio, il piede si muove vicino a terra senza essere di sicuro appoggiato"
        lines.append(f"- **{name}**: {why or 'non misurabile'}. Dettaglio: {items[key]['detail']}")
    if not by["not-measurable"]:
        lines.append("Nessuna voce.")

    lines.extend(["", "## Parti del corpo indovinate, non viste dal video", ""])
    if guessed:
        lines.extend(["| Parte | Fotogrammi | Quali (della clip) |", "| --- | --- | --- |"])
        lines.extend(f"| {part} | {n} su {result['frames']} | {where} |" for part, n, where in guessed)
    else:
        lines.append("Nessuna parte principale risulta sotto la soglia di confidenza. Non garantisce la profondità.")
    lines.extend(["", "Le dita seguono il video dove la mano è stata vista; altrove hanno una posa rilassata, "
                  "o si chiudono sulla presa."
                  + (f" {facts['rigid']} ossa (accessori, parti senza corrispondente nel video) restano rigide."
                     if facts["rigid"] else ""), "", "## Da sapere", ""])
    lines.extend(f"- {note}" for note in facts["notes"])
    lines.extend(["", "## Pannello di revisione", "",
                  "Fotogrammi, punti 2D e suggerimenti sono in `pannello/`, numerati come la clip.", "",
                  "```sh", facts["command"], "```", ""])
    path.write_text("\n".join(lines), encoding="utf-8")


# ---- the chain ------------------------------------------------------------------------------
def run(settings: Settings, reader=read_video) -> dict:
    """The whole chain. `reader(settings, workdir) -> Motion path` can be replaced in tests."""
    if settings.keys and settings.loop:
        raise ValueError("--keys e --loop insieme non sono supportati: prima il ritmo, poi il ciclo")
    if not Path(settings.video).is_file():
        raise ValueError(f"video non trovato: {settings.video}")
    skeleton = find_character(settings.character)
    out = Path(settings.outdir).resolve()
    check_target(out)
    work = out / "lavoro"
    work.mkdir(parents=True, exist_ok=True)
    name = settings.name or Path(settings.video).stem
    say = lambda text: print(text, flush=True)  # noqa: E731

    say("1/6 lettura del video")
    reading = Path(reader(settings, work))
    read = Motion.load(str(reading))
    kp2d = str(reading)[:-4] + ".kp2d.npz"

    say("2/6 pulizia della cattura")
    skids = {"skids": tuple(settings.skids), "auto_skid": settings.auto_skid}
    captured = clean(apply_visibility(read, kp2d), Options(feet=settings.feet, **skids))
    captured.save(str(work / "pulita.npz"))

    say("3/6 passaggio sul personaggio")
    rig = load_rig(str(skeleton))
    limits = grips_file.load(settings.constraints) if settings.constraints else None
    moved = retarget(captured, rig, limits, settings.in_place, gait=settings.gait)
    dropped_fix = 0.0
    if settings.body_fix:
        fixed_take = body.fix(moved, rig)
        snap = largest_turn(fixed_take)
        if snap > gate.POP_DEG >= largest_turn(moved):
            dropped_fix = snap  # the correction broke a clean take: keep the take as it was
        else:
            moved = fixed_take
    moved_metrics = metrics.measure(moved, rig, captured)
    moved.save(str(work / "rig.npz"))
    mapping = role_map(rig, moved)

    say("4/6 pulizia sul personaggio")
    # Gaps were already filled on the capture: filling again would undo the retarget's feet and grips.
    final = clean(apply_visibility(moved, kp2d, mapping),
                  Options(loop=settings.loop, in_place=settings.in_place, keys=tuple(settings.keys),
                          fill_below=0.0, feet=settings.feet, mapping=mapping, **skids))
    final.save(str(out / f"{name}.npz"))

    say("5/6 esportazione GLB")
    glb = out / f"{name}.glb"
    export_glb(final, str(skeleton), str(glb), name)

    say("6/6 verifica sul GLB")
    exported = import_glb(str(glb), name)
    if exported.frames != final.frames or exported.names != final.names:
        raise ValueError(f"il GLB ha {exported.frames} fotogrammi, la clip {final.frames}")
    drift = float(np.linalg.norm(exported.pos - final.pos, axis=2).max()) * 100
    # A .glb holds no confidence, contacts or flags: take them from the clip that made it.
    exported.conf, exported.contacts = final.conf, final.contacts
    exported.keyposes, exported.meta = final.keyposes, dict(final.meta)
    wren = any(n.startswith("DEF-") for n in exported.names) and "wren" in skeleton.name.lower()
    result = gate.run(exported, kp2d=kp2d, source=moved if settings.keys else None,
                      keys=tuple(settings.keys), glb=str(glb) if wren else None, clip=name if wren else None,
                      mapping=mapping, claimed=read)
    (out / "gate.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

    panel = write_panel(out, final, reading)

    gem = read.meta.get("from") == "gem-x+mediapipe"
    notes = []
    fixed_clock = read.meta.get("retimed")
    if fixed_clock:
        old = "sample_fps" not in read.meta  # computed before run.py gave GEM the true pictures
        notes.append(f"Movimento a scatti regolari (periodo {fixed_clock['period']} fotogrammi"
                     f"{'' if old else ' del video'}): ritmo riparato, pulsazione da {fixed_clock['lag_before']} a "
                     f"{fixed_clock['lag_after']}."
                     + (" Rifare GEM-X dal video dà un risultato migliore." if old else
                        " Lo scatto è nel filmato di partenza."))
    if not gem:
        notes.append("Solo MediaPipe: la profondità da una camera sola è debole. Con GEM-X il risultato è migliore.")
    error = read.meta.get("camera_error_px")
    if gem:
        height = float(np.ptp(load_kp2d(kp2d, read)[0][:, :, 1], axis=1).mean())
        notes.append(f"Scarto tra presa GEM e video: {error} px (persona alta circa {height:.0f} px).")
        if error > 0.08 * height:
            notes.append("**Presa e video combaciano male: controllare che sia lo stesso filmato.**")
    if "limb_error_deg" in moved_metrics:
        notes.append(f"Retargeting: errore medio di direzione degli arti rispetto alla cattura "
                     f"{moved_metrics['limb_error_deg']}°.")
    for label, take in (("cattura", captured), ("personaggio", final)):
        report = take.meta["clean"]
        major = Roles(take, mapping if take is final else None).major(take)
        filled = [f for f in report["filled"] if take.names.index(f[0]) in major]
        if filled:
            joints = sorted({f[0] for f in filled})
            notes.append(f"Pulizia ({label}): {len(filled)} tratti non visti del corpo (dita escluse) "
                         f"ricostruiti per interpolazione: {', '.join(joints)}.")
    if not settings.feet:
        notes.append("Piedi non bloccati dalla pulizia (--no-feet). Il retargeting li pianta comunque.")
    for grip in final.meta.get("grip_report", []):
        notes.append(f"Presa {grip['type']} {grip['hand']}: errore del palmo {grip['palm_error_cm_max']} cm "
                     f"nel retargeting ({'ok' if grip['ok'] else 'fuori limite'}); sul GLB vale la voce Impugnature.")
    report = final.meta["clean"]
    if final.meta.get("skids"):
        notes.append(f"Sbandate lasciate scorrere dalla pulizia: {final.meta['skids']}. La voce Piedi fermi esenta "
                     "solo quelle dichiarate con `--skid`: quelle riconosciute in automatico vengono giudicate "
                     "e vanno guardate a occhio.")
    if dropped_fix:
        notes.append(f"**Correzione di corpo e terreno scartata**: introduceva uno scatto di {dropped_fix:.0f}° "
                     "(difetto di retarget/body.py). Controllare a occhio braccia contro busto e abiti.")
    fixed = final.meta.get("body", {})
    after = fixed.get("after", {})
    for side, label in (("L", "sinistro"), ("R", "destro")):
        frames = after.get(f"arm_in_body_frames.{side}", 0)
        if frames:
            notes.append(f"Il braccio {label} entra nel corpo per {after[f'arm_in_body_cm.{side}']} cm in "
                         f"{frames} fotogrammi (stima del retargeting): guardare a occhio.")
    if fixed.get("lift_cm_max"):
        notes.append(f"Corpo sollevato fino a {fixed['lift_cm_max']} cm per non entrare nel terreno.")
    if not wren:
        notes.append("Il controllo delle articolazioni di Wren non si applica a questo personaggio.")
    if panel["outside_video"]:
        notes.append(f"{panel['outside_video']} fotogrammi cadono prima dell'inizio del video.")
    notes.append(f"Differenza massima tra clip calcolata e GLB: {drift:.2f} cm.")

    facts = {"name": name, "video": str(Path(settings.video).resolve()), "skeleton": str(skeleton),
             "glb": str(glb), "path": "GEM-X (corpo) + MediaPipe (onestà, mani, punti 2D)" if gem
             else "solo MediaPipe", "offset_s": panel["offset_s"], "source_fps": panel["source_fps"],
             "rigid": len(final.meta.get("rigid_bones", [])), "notes": notes, "command": panel["command"]}
    write_report(out / "report.md", facts, result, guessed_parts(final, mapping))
    say(f"{result['verdict']}: {out / 'report.md'}")
    return result


def parse(argv: list[str] | None = None) -> Settings:
    """Command line -> Settings."""
    ap = argparse.ArgumentParser(prog="python -m tools.mocap.studio.pipeline",
                                 description="Dal video alla clip di gioco, con verifica e rapporto.")
    ap.add_argument("video")
    ap.add_argument("outdir")
    source = ap.add_mutually_exclusive_group()
    source.add_argument("--gem", default="", help="presa GEM-X (npz di extract.py o di from_gem)")
    source.add_argument("--mediapipe", action="store_true", help="solo MediaPipe anche se GEM_DIR è impostata")
    ap.add_argument("--character", default="wren", help="nome in assets/art/3d/characters o file .glb")
    ap.add_argument("--name", default="", help="nome della clip (predefinito: quello del video)")
    ap.add_argument("--keys", type=pairs, default=(), help="ritmo, sorgente:clip[,sorgente:clip...]")
    ap.add_argument("--loop", action="store_true", help="la ripresa è un ciclo")
    ap.add_argument("--in-place", action="store_true", help="clip sul posto (cicli di gioco)")
    ap.add_argument("--no-feet", action="store_true", help="non bloccare i piedi (scivolate volute)")
    ap.add_argument("--constraints", default="", help="prese e appoggi in JSON (vedi retarget/README.md)")
    ap.add_argument("--gait", action="store_true", help="camminata o corsa: polsi in linea con gli avambracci")
    ap.add_argument("--no-body", action="store_true", help="salta la correzione di abiti e terreno")
    ap.add_argument("--skid", type=parse_skids, default=[], help="sbandate volute, piede:primo:ultimo[,...]")
    ap.add_argument("--no-auto-skid", action="store_true", help="blocca ogni appoggio non dichiarato")
    a = ap.parse_args(argv)
    return Settings(a.video, a.outdir, a.gem, a.mediapipe, a.character, a.name, a.keys, a.loop,
                    a.in_place, not a.no_feet, a.constraints, a.gait, not a.no_body, tuple(a.skid),
                    not a.no_auto_skid)


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    try:
        return EXIT[run(parse(argv))["verdict"]]
    except (ValueError, FileNotFoundError, ImportError, subprocess.CalledProcessError) as error:
        print(f"errore: {error}", file=sys.stderr)
        return BROKEN


if __name__ == "__main__":
    sys.exit(main())
