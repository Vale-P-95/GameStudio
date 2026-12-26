"""Oggetti di scena visti da vicino: rifa' gli arredi sciolti di interiors/furniture con doghe, vimini, funi e assi vere (D-055, zero crediti).
Uso: python tools/blender/props_fine/run.py <cartella hp_house_kit> <cartella interiors> [nomi...]   (Blender 5.3 come modulo bpy)
Le stanze gia' costruite non cambiano: hanno gli arredi dentro il proprio GLB. Una famiglia e' un file *.py di questa cartella che aggiunge
funzioni (random) -> MB a FINE, con lo stesso nome dell'arredo che sostituisce: stessa origine, stesso ingombro, fronte verso -Y."""
import glob, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = sys.argv[3:]
sys.argv = [f"{BASE}/hollow_plains_interiors.py", sys.argv[1], sys.argv[2], "furniture"]
__file__ = sys.argv[0]
_t = open(__file__).read().rstrip()
assert _t.endswith("\nmain()")
exec(compile(_t[:-len("main()")], "hollow_plains_interiors.py", "exec"), globals())
FINE = {}
exec(compile(open(f"{BASE}/props_fine/lib.py").read(), "lib.py", "exec"), globals())
for _f in sorted(glob.glob(f"{BASE}/props_fine/*.py")):
    if os.path.basename(_f) not in ("lib.py", "run.py") and not os.path.basename(_f).startswith("kit_"):
        try:
            exec(compile(open(_f).read(), os.path.basename(_f), "exec"), globals())
        except Exception as e:
            print("FINE Error: famiglia non caricata", _f, repr(e))
print("FINE", len(FINE), "sconosciuti:", [n for n in NAMES if n not in FINE])
FURNITURE = {n: f for n, f in FINE.items() if not NAMES or n in NAMES}
write_props = lambda export: {}
main()
