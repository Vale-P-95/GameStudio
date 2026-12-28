"""La sabbia del porto prima e dopo sul PC, con un comando: millisecondi e memoria video.

Uso, dalla radice di una copia di lavoro gia' importata e senza modifiche:
    python tools/godot/sand_bench.py GODOT CARTELLA [--base COMMIT]

E' harbour_water_bench.py a 2560 x 1440, senza filmato; il "prima" rimette per un momento
narrows_porto.gd com'era senza la sabbia. Il confronto e' in CARTELLA/confronto.md.
"""

import subprocess
import sys

import harbour_water_bench as bench


def lancia(godot, uscita, *altro, prima=()):
    comando = [godot, "--path", ".", "--rendering-method", "forward_plus", "--resolution", "2560x1440"]
    comando += ["--windowed", *prima, bench.SCENA, "--", str(uscita), *altro]
    print("lancio:", " ".join(comando), flush=True)
    subprocess.run(comando, check=True, timeout=bench.LIMITE)


if __name__ == "__main__":
    bench.ACQUA = ["src/levels/narrows_porto/narrows_porto.gd"]
    bench.lancia = lancia
    if "--base" not in sys.argv:
        added = bench.git("log", "--diff-filter=A", "--format=%H", "-1", "--",
                          "src/levels/narrows_porto/sabbia.gdshader").decode().strip()
        sys.argv += ["--base", added + "~1"]
    sys.argv.append("--senza-film")
    bench.main()
