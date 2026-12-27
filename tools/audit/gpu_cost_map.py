#!/usr/bin/env python3
"""Tabella di dove vanno i millisecondi della scheda grafica, parte per parte e passata per passata.

Uso:
  python tools/audit/gpu_cost_map.py --godot <eseguibile> --land hollow_plains \
      --views borgo_alto,piazza_alto,arrivo --out <cartella> [--size 2560x1440] [--rounds 2] [--only rebuild|ground] [--pictures]
  python tools/audit/gpu_cost_map.py --log <registro già salvato> --out <cartella>

Avvia tools/godot/gpu_cost_map.tscn con --gpu-profile, salva il registro in <cartella>/<terra>.log
e scrive <cartella>/<terra>.md. Il guadagno di una riga è quanto costa quella parte: "tutto" meno
la vista senza la parte. Le parti si coprono a vicenda, quindi la somma non fa il totale.
Con --pictures salva in <cartella>/immagini anche le varianti che cambiano l'immagine (foglie con
bordo netto, bordi e colori separati), da confrontare a occhio con "tutto".
"""

import argparse
import re
import statistics
import subprocess
from collections import defaultdict
from pathlib import Path

PASS = re.compile(r"^\s*-(.+): ([0-9.]+)ms\s*$")
WHOLE = "tutto"
SMALLEST_PASS = 0.05


def read(lines):
    """Per vista e variante: millisecondi, chiamate, triangoli e passate."""
    found = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    here = None
    for line in lines:
        line = line.rstrip("\n")
        if line.startswith("COSTMAP|BEGIN|"):
            _, _, view, variant = line.split("|")
            here = found[view][variant]
            passes = defaultdict(float)
            frames = 0
        elif line.startswith("COSTMAP|DONE|") and here is not None:
            ms, draws, triangles, *memory = line.split("|")[2:]
            here["ms"].append(float(ms))
            here["draws"].append(int(draws))
            here["triangles"].append(int(triangles))
            if memory:
                here["memory"].append(int(memory[0]))
            for name, total in passes.items():
                here["pass " + name].append(total / max(frames, 1))
            here = None
        elif here is not None:
            if line.startswith("GPU PROFILE"):
                frames += 1
            match = PASS.match(line)
            if match:
                passes[match[1].strip()] += float(match[2])
    return found


def table(found):
    out = []
    for view, variants in found.items():
        whole = variants[WHOLE]
        if not whole["ms"]:
            continue
        base = statistics.mean(whole["ms"])
        spread = max(whole["ms"]) - min(whole["ms"])
        out += [f"## {view}: {base:.2f} ms", ""]
        out += [f"Scarto fra le misure uguali: {spread:.2f} ms. Sotto questo valore è rumore.", ""]
        out += [
            "| Variante | Risparmio (ms) | Chiamate in meno | Triangoli in meno | Memoria video in più (MB) |",
            "|---|---|---|---|---|",
        ]
        rows = []
        for name, data in variants.items():
            if name == WHOLE or not data["ms"]:
                continue
            rows.append(
                (
                    base - statistics.mean(data["ms"]),
                    name,
                    statistics.mean(whole["draws"]) - statistics.mean(data["draws"]),
                    statistics.mean(whole["triangles"]) - statistics.mean(data["triangles"]),
                    statistics.mean(data["memory"]) - statistics.mean(whole["memory"]) if data["memory"] else 0.0,
                )
            )
        for saved, name, draws, triangles, memory in sorted(rows, reverse=True):
            out.append(f"| {name} | {saved:.2f} | {draws:.0f} | {triangles / 1000:.0f}k | {memory:.0f} |")
        passes = {k[5:]: statistics.mean(v) for k, v in whole.items() if k.startswith("pass ")}
        if passes:
            out += ["", "| Passata | ms |", "|---|---|"]
            for name, ms in sorted(passes.items(), key=lambda item: -item[1]):
                if ms >= SMALLEST_PASS:
                    out.append(f"| {name} | {ms:.2f} |")
        out.append("")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--godot")
    parser.add_argument("--land", default="hollow_plains")
    parser.add_argument("--views", default="borgo_alto,piazza_alto,arrivo")
    parser.add_argument("--size", default="2560x1440")
    parser.add_argument("--rounds", default="2")
    parser.add_argument("--only", choices=["rebuild", "ground"], help="solo i modi di ricostruire o solo il terreno")
    parser.add_argument("--pictures", action="store_true")
    parser.add_argument("--log")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    log = Path(args.log) if args.log else out / f"{args.land}.log"
    if not args.log:
        if not args.godot:
            parser.error("serve --godot oppure --log")
        command = [args.godot, "--gpu-profile", "--disable-vsync", "--path", str(Path(__file__).parents[2])]
        command += ["--resolution", args.size, "res://tools/godot/gpu_cost_map.tscn"]
        command += ["--", args.land, args.views, args.rounds]
        command += [args.only or "all"]
        if args.pictures:
            pictures = (out / "immagini").resolve()
            pictures.mkdir(exist_ok=True)
            command.append(pictures.as_posix())
        with log.open("w", encoding="utf-8") as sink:
            subprocess.run(command, stdout=sink, stderr=subprocess.STDOUT, check=False)
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    if "COSTMAP|END" not in lines:
        print(f"attenzione: la corsa non è arrivata in fondo, vedi {log}")
    report = out / f"{log.stem}.md"
    report.write_text(table(read(lines)), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
