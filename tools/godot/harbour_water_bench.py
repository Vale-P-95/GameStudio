"""Misura e filma il mare del porto, prima e dopo, con un comando solo.

Uso, dalla radice di una copia di lavoro gia' importata e senza modifiche:
    python tools/godot/harbour_water_bench.py GODOT CARTELLA [--base RAMO]

1. misura il mare di adesso, tutto e senza le sue parti, e Wren che attraversa l'acqua;
2. filma la camminata di giorno e al tramonto (camminata.avi);
3. rimette per un momento i soli file dell'acqua com'erano in RAMO, misura di nuovo, li riporta a posto.

Scrive le due misure in CARTELLA/dopo e CARTELLA/prima, e il confronto in CARTELLA/confronto.md.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

SCENA = "res://tools/godot/harbour_water_bench.tscn"
ACQUA = [
    "assets/art/shaders/harbour_sea.gdshader",
    "assets/art/shaders/harbour_waves.gdshaderinc",
    "src/levels/narrows_porto/greybox.gdshader",
    "src/levels/narrows_porto/harbour_sea.gd",
    "src/levels/narrows_porto/harbour_swell.gd",
    "src/levels/narrows_porto/data/porto_mare.bin",
]
LIMITE = 900  # s, oltre qualcosa si e' fermato


def lancia(godot, uscita, *altro, prima=()):
    comando = [godot, "--path", ".", "--rendering-method", "forward_plus", "--resolution", "1920x1080"]
    comando += ["--windowed", *prima, SCENA, "--", str(uscita), *altro]
    print("lancio:", " ".join(comando), flush=True)
    subprocess.run(comando, check=True, timeout=LIMITE)


def git(*parole):
    return subprocess.run(["git", *parole], check=True, capture_output=True).stdout


def confronto(cartella):
    prima, dopo = (json.loads((cartella / n / "harbour_water_bench.json").read_text()) for n in ("prima", "dopo"))
    righe = [
        f"# Mare del porto, prima e dopo ({dopo['gpu']}, {dopo['resolution']})",
        "",
        "Millisecondi della scheda video (mediana) e memoria video in MB.",
        "",
        "| Vista | Senza mare | Prima | Dopo | Memoria prima | Memoria dopo |",
        "|---|---|---|---|---|---|",
    ]
    for vista, casi in dopo["views"].items():
        a, b = prima["views"][vista]["mare_intero"], casi["mare_intero"]
        righe.append(
            f"| {vista} | {casi['mare_nascosto']['gpu_ms']} | {a['gpu_ms']} | {b['gpu_ms']} "
            f"| {a['video_mb']} | {b['video_mb']} |"
        )
    for luce, b in dopo["walk"].items():
        a = prima["walk"][luce]
        righe.append(
            f"| Wren in acqua, {luce} | | {a['gpu_ms']} | {b['gpu_ms']} | {a['video_mb']} | {b['video_mb']} |"
        )
    righe += ["", "Quanto costa ogni parte (ms in meno senza di lei, o in piu' per pioggia e barile):", ""]
    for vista, casi in dopo["views"].items():
        intero = casi["mare_intero"]["gpu_ms"]
        parti = [f"{n} {c['gpu_ms'] - intero:+.2f}" for n, c in casi.items() if not n.startswith("mare_")]
        righe.append(f"- {vista}: {', '.join(parti)}")
    (cartella / "confronto.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("godot")
    p.add_argument("cartella", type=Path)
    p.add_argument("--base", default="origin/claude/project-thread-d940m1")
    p.add_argument("--senza-film", action="store_true")
    a = p.parse_args()
    if git("status", "--porcelain", "--", *ACQUA).strip():
        sys.exit("I file dell'acqua hanno modifiche non salvate: non li tocco.")
    git("rev-parse", "--verify", a.base)
    a.cartella = a.cartella.resolve()
    (a.cartella / "prima").mkdir(parents=True, exist_ok=True)
    (a.cartella / "dopo").mkdir(exist_ok=True)
    lancia(a.godot, a.cartella / "dopo", prima=["--disable-vsync"])
    if not a.senza_film:
        film = ["--fixed-fps", "60", "--write-movie", str(a.cartella / "camminata.avi")]
        lancia(a.godot, a.cartella / "dopo", "--film", prima=film)
    try:
        git("checkout", a.base, "--", *ACQUA)
        lancia(a.godot, a.cartella / "prima", "--brief", prima=["--disable-vsync"])
    finally:
        git("checkout", "HEAD", "--", *ACQUA)
    confronto(a.cartella)


if __name__ == "__main__":
    main()
