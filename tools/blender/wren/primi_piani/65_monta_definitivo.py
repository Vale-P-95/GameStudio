"""Monta Wren definitivo per Godot: luce cotta nei vertici, normali dell'occhio, un GLB solo con ossa ed espressioni.

Va lanciato dopo 30_farsetto_coperto.py; le versioni leggere le fa poi 24_lod.py e `esporta` chiude.
Uso: python3 65_monta_definitivo.py prepara ingresso.blend uscita.blend cartella_luci
     python3 65_monta_definitivo.py abiti ingresso.blend uscita.blend cartella_luci
     python3 65_monta_definitivo.py esporta con_lod.blend uscita.glb
"""

import sys

import bpy
import numpy as np

passo, ingresso, uscita = sys.argv[1:4]
bpy.ops.wm.open_mainfile(filepath=ingresso)
pezzi = [o for o in bpy.data.objects if o.type == "MESH"]
# pezzo -> file con la luce del cielo per vertice (l'alfa del colore)
LUCI = {f"wren_{p}_{lato}": f"{p}_{lato}.npy" for p in ("mano", "occhio") for lato in ("dx", "sx")}
LUCI["wren_capelli"] = "wren_capelli_t.npy"
FODERATI = ("w_giacca", "w_colletto", "w_stivali", "w_braghe", "w_bracciale")
ORLO = 1.12  # metri: sotto, il farsetto esce dalla giacca


def colore_vertici(o, luce):
    me = o.data
    z = np.ones((len(me.vertices), 4), np.float32)
    tinta = me.color_attributes.get("tinta")
    if tinta:
        a = np.zeros(len(tinta.data) * 4, np.float32)
        tinta.data.foreach_get("color", a)
        z[:, :3] = np.clip(a.reshape(-1, 4)[:, :3] / 1.7, 0, 1)
    z[:, 3] = np.sqrt(np.clip(luce.mean(1), 0, 1))
    for c in list(me.color_attributes):
        me.color_attributes.remove(c)
    c = me.color_attributes.new("tinta", "FLOAT_COLOR", "POINT")
    c.data.foreach_set("color", z.ravel())


if passo == "prepara":
    for o in pezzi:
        if o.name in LUCI:
            colore_vertici(o, np.load(f"{sys.argv[4]}/{LUCI[o.name]}"))
        if o.name.startswith("wren_occhio"):
            # il disco dell'iride guarda dritto: la sua normale e' l'asse dell'occhio, anche sull'orlo della pupilla
            u = o.data.uv_layers.active.data
            n = [x.vector[:] for x in o.data.corner_normals]
            for i in range(len(n)):
                if ((u[i].uv[0] - 0.5) ** 2 + (u[i].uv[1] - 0.5) ** 2) ** 0.5 < 0.27:
                    n[i] = (0, -1, 0)
            o.data.normals_split_custom_set(n)
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=False)
elif passo == "abiti":
    # la fodera ha le stesse UV del cuoio che le sta sopra: la luce cotta in una texture non puo' distinguerle, quella dei vertici si'
    for o in pezzi:
        strato = o.data.color_attributes.get("strato")
        if not strato:
            continue
        if o.name.startswith(FODERATI):
            luce = np.sqrt(np.clip(np.load(f"{sys.argv[4]}/{o.name}.npy").mean(1), 0, 0.96))
        else:
            luce = np.ones(len(o.data.vertices))  # 1 = vale la texture
            if o.name.startswith("w_farsetto"):  # l'orlo si vede tutto intorno e la texture ci lascia trattini neri
                v = np.load(f"{sys.argv[4]}/{o.name}.npy").mean(1)
                orlo = (np.array([p.co.z for p in o.data.vertices]) < ORLO) & (v > 0.35)
                luce[orlo] = np.sqrt(np.clip(v[orlo], 0, 0.96))
        giri = [c.vertex_index for c in o.data.loops] if strato.domain == "CORNER" else range(len(luce))
        for d, i in zip(strato.data, giri):
            d.color = (*d.color[:3], luce[i])
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=False)
else:
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.type in ("MESH", "ARMATURE"):
            o.hide_set(False)
            o.select_set(True)
    for o in pezzi:
        colori = o.data.color_attributes
        for nome in ("strato", "tinta", "Color"):
            if nome in colori:
                colori.active_color = colori[nome]
                colori.render_color_index = list(colori).index(colori[nome])
                break
    bpy.ops.export_scene.gltf(
        filepath=uscita, use_selection=True, export_format="GLB", export_materials="PLACEHOLDER", export_tangents=True,
        export_vertex_color="ACTIVE", export_active_vertex_color_when_no_material=True, export_all_vertex_colors=False,
        export_apply=False, export_skins=True, export_morph=True, export_morph_normal=True, export_morph_tangent=False,
        export_animations=False, export_influence_nb=4,
    )  # fmt: skip
print("OK", passo, len(pezzi), "pezzi")
