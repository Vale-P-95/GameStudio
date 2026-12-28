"""Toglie dai fianchi del farsetto (w_farsetto_sotto, il pezzo sotto la giacca) la schiena e il giro delle spalle.

Con un braccio avanti quelle facce bucavano il cuoio dietro la spalla. La giacca le copre sempre: restano il davanti,
che si vede dall'apertura, una fascia sopra l'orlo per quando la giacca si alza e il bordo sotto il colletto.
Stessa cosa per la fodera della giacca sulle spalle, che spuntava in due triangolini.
La distanza dalla giacca non basta a riconoscerle: all'attacco della manica il raggio esce dentro la manica vuota.
Uso: python3 30_farsetto_coperto.py ingresso.blend uscita.blend
"""

import sys

import bpy  # isort: skip  (va prima di bmesh: bpy da Python carica i moduli di Blender)
import bmesh  # isort: skip

DAVANTI = -0.03  # metri in y: piu' avanti di qui il farsetto si vede dall'apertura
FASCIA = 0.10  # metri di farsetto che restano sopra l'orlo della giacca
COLLO = 1.51  # metri da terra: piu' su il farsetto si vede dentro il colletto
SPALLA = (
    0.09,
    1.25,
)  # la fodera si toglie piu' in fuori e piu' in alto di cosi' (x, z)

ingresso, uscita = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=ingresso)
for livello in [x for x in ("", "_l1") if "w_farsetto_sotto" + x in bpy.data.objects]:
    farsetto, giacca = (
        bpy.data.objects["w_farsetto_sotto" + livello],
        bpy.data.objects["w_giacca" + livello],
    )
    orlo = min(v.co.z for v in giacca.data.vertices)
    b = bmesh.new()
    b.from_mesh(farsetto.data)
    prima = len(b.faces)
    centri = [(f, f.calc_center_median()) for f in b.faces]
    via = [f for f, c in centri if c.y > DAVANTI and orlo + FASCIA < c.z < COLLO]
    bmesh.ops.delete(b, geom=via, context="FACES")
    b.to_mesh(farsetto.data)
    farsetto.data.update()
    b.free()
    print(f"farsetto_sotto{livello}: {prima} facce, tolte {len(via)}")
for livello in [x for x in ("", "_l1", "_l2") if "w_giacca" + x in bpy.data.objects]:
    giacca = bpy.data.objects["w_giacca" + livello]
    b = bmesh.new()
    b.from_mesh(giacca.data)
    fodera = b.faces.layers.int["fodera"]
    centri = [(f, f.calc_center_median()) for f in b.faces if f[fodera]]
    via = [f for f, c in centri if SPALLA[0] < abs(c.x) < 0.2 and c.z > SPALLA[1]]
    bmesh.ops.delete(b, geom=via, context="FACES")
    b.to_mesh(giacca.data)
    giacca.data.update()
    b.free()
    print(f"fodera giacca{livello}: {len(centri)} facce, tolte {len(via)}")
bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)
