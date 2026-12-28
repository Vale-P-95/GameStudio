"""La sabbia del porto prima e dopo sul PC, con un comando: millisecondi e memoria video.

Uso, dalla radice di una copia di lavoro gia' importata e senza modifiche:
    python tools/godot/sand_bench.py GODOT CARTELLA [--prova]

E' harbour_water_bench.py a 2560 x 1440, senza filmato; il "prima" rimette per un momento
narrows_porto.gd com'era senza la sabbia. Il confronto e' in CARTELLA/confronto.md.
"""

import sys

import harbour_water_bench as bench

if __name__ == "__main__":
    bench.ACQUA = ["src/levels/narrows_porto/narrows_porto.gd"]
    arrivo = bench.git("log", "--diff-filter=A", "--format=%H", "-1", "--", "src/levels/narrows_porto/sabbia.gdshader")
    bench.PRIMA = bench.git("rev-parse", arrivo.decode().strip() + "~1").decode().strip()
    sys.argv.append("--senza-film")
    bench.main()
