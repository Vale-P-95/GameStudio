#!/usr/bin/env python3
"""Misura la zona allargata del porto con il banco della versione che si sta misurando.

  python misura_zona.py <Godot> <copia> <cartella d'uscita> [punti=costi.json]

Mette zona_costo nella copia (cartella non versionata), lancia Godot e la toglie.
"""

import shutil
import subprocess
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent


def main(godot, copia, uscita, *altro):
    posto = Path(copia) / "tools" / "godot" / "_zona"
    posto.mkdir(parents=True, exist_ok=True)
    try:
        for nome in ("zona_costo.gd", "zona_costo.tscn"):
            shutil.copy(QUI / nome, posto / nome)
        comando = [godot, "--path", copia, "--rendering-method", "forward_plus", "--disable-vsync"]
        comando += ["res://tools/godot/_zona/zona_costo.tscn", "--", uscita, "2560x1440", "insieme", *altro]
        return subprocess.run(comando, check=False).returncode
    finally:
        shutil.rmtree(posto, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
