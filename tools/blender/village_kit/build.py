"""Kit del villaggio: botteghe, case dalle forme diverse, strutture ed edifici delle altre terre, in Blender e senza crediti (D-055).

Uso:  python tools/blender/village_kit/build.py <cartella atlante case> <uscita> [nomi...]
Riusa le primitive di hollow_plains_house_kit.py (pietre, travi, assi, erba) e aggiunge tinte, tetti e forme nuove.
Ogni edificio e' una funzione (random) -> (MB, scatole di collisione): fronte verso -Y, origine al centro a terra, metri.
Con una lista di nomi rifa' solo quelli: piu' processi in parallelo non si pestano, le statistiche vanno in <uscita>/stats/.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/../hollow_plains_house_kit.py").read()
exec(compile(_src[:_src.index("\nFAST = ")], "hollow_plains_house_kit.py", "exec"), globals())
exec(compile(_src[_src.index("import struct\ndef patch"):_src.index("from PIL import Image as PI")], "patch", "exec"), globals())
for part in ("parts.py", "forms.py", "wear.py", "craft.py", "shops.py", "houses.py", "structures.py", "lands.py", "links.py", "yards.py", "keep.py", "levels.py", "cedar.py", "ruins.py", "marsh.py", "vales.py", "square.py", "coast.py", "hold.py", "avenue.py", "gorge.py", "floe.py", "bamboo.py", "shrine.py", "farm.py", "sink.py", "hand.py", "floe_coast.py", "city.py", "linen.py", "tales.py", "cedar_rites.py", "cedar_homes.py", "sawmill.py", "boats.py", "scenery.py", "chancery.py", "archive.py", "canal204.py", "aqueduct207.py", "gardens206.py", "eight_signs.py", "eight_goods.py", "signs.py", "street201.py", "crafts_marsh.py", "cedar_flora.py", "eight_land.py", "eight_green.py", "eight_edge.py", "cedar_marks.py", "cedar_camp.py", "cedar_stones.py", "cedar_rooted.py", "little_folk.py", "base.py", "little_folk.py", "cedar_hives.py", "cedar_hunt.py", "cedar_ropes.py", "cedar_loft.py"): exec(compile(open(f"{HERE}/{part}").read(), part, "exec"), globals())
ONLY = [a for a in sys.argv[3:] if not a.startswith("--")]
os.makedirs(f'{OUT}/stats', exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); MATS = materials(); sc = bpy.context.scene
MATS.append(MATS[1].copy()); MATS[2].name = "M_HP_HouseLeaf"                                       # terza superficie: foglie a doppia faccia coi colori dei vertici, senza contorno
MATS.append(MATS[2].copy()); MATS[3].name = "M_HP_HouseCloth"                                      # quarta superficie: stoffa, nel gioco prende storybook_cloth.gdshader e si muove al vento
MATS.append(MATS[2].copy()); MATS[4].name = "M_HP_Limestone"                                        # quinta superficie: calcare, nel gioco prende la superficie condivisa stone_city
for n_ in ("M_HP_FloeRock", "M_HP_FloeIce", "M_HP_FloeBone", "M_HP_FloeWood"): MATS.append(MATS[2].copy()); MATS[-1].name = n_               # dalla sesta alla nona: ardesia, ghiaccio, osso e legno di Floe (triplanari nel gioco)
from PIL import Image as PI
SMALL = tempfile.mkdtemp()
for im in list(bpy.data.images):
    if im.filepath: p = f"{SMALL}/{os.path.basename(im.filepath)}"; PI.new("RGB", (4, 4), (128, 128, 255)).save(p); im.filepath = p; im.reload()
def check(me):
    bad = sum(p.area < 1e-9 for p in me.polygons); uvs = me.uv_layers[0].data; out = sum(not (-.001 <= q.uv.x <= 1.001 and -.001 <= q.uv.y <= 1.001) for q in uvs); used = set(i for p in me.polygons for i in p.vertices); nan = sum(any(c != c for c in v.co) for v in me.vertices); return [bad, out, len(me.vertices)-len(used), nan]
stats = {}; tri = lambda me: sum(len(p.vertices)-2 for p in me.polygons)
def is_lit(me):
    """Vero se qualche faccia usa la cella accesa dell'atlante: solo quei pezzi leggono la mappa di emissione."""
    u = [q.uv for q in me.uv_layers[0].data]; return any(LITC[0] <= q.x <= LITC[0]+LITC[2] and LITC[1] <= q.y <= LITC[1]+LITC[3] for q in u)
def export(o, path, imgs=True):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_vertex_color='ACTIVE', export_yup=True, export_animations=False)
    if imgs: patch(path, "hp_village_kit"); surface_maps(path, is_lit(o.data)); fix_uri(path)
ORDER = {n: i for i, n in enumerate(("M_HP_HouseGrass", "M_HP_HouseKit", "M_HP_HouseLeaf", "M_HP_HouseCloth", "M_HP_Limestone"))}
def surface_maps(path, lit=False):
    """Collega al materiale dell'atlante il rilievo pulito e la mappa ORM di Material Maker (occlusione, rugosita', metallo)."""
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n])
    for me_ in j["meshes"]: me_["primitives"].sort(key=lambda p: ORDER.get(j["materials"][p["material"]]["name"], 9) if "material" in p else 9)   # erba, kit, foglie: Godot non legge i colori sulla prima
    for im in j.get("images", []): im["uri"] = im["uri"].replace("hp_house_kit/hp_house_kit_normal.png", "hp_village_kit/hp_village_kit_relief.png"); im["name"] = im["uri"].split("/")[-1][:-4]
    for m in j["materials"]:
        if m["name"] != "M_HP_HouseKit": continue
        k = next((i for i, im in enumerate(j.get("images", [])) if "orm" in im["uri"]), None)
        if k is None: j.setdefault("images", []).append({"mimeType": "image/png", "name": "hp_house_kit_orm", "uri": "../hp_house_kit/hp_house_kit_orm.png"}); j.setdefault("textures", []).append({"sampler": 0, "source": len(j["images"])-1}); k = len(j["textures"])-1
        m["normalTexture"]["scale"] = 1.; m["occlusionTexture"] = {"index": k, "strength": .6}; m["pbrMetallicRoughness"].update(metallicRoughnessTexture={"index": k}, metallicFactor=1., roughnessFactor=1.)
        if lit: j.setdefault("images", []).append({"mimeType": "image/png", "name": "hp_village_kit_glow", "uri": "../hp_village_kit/hp_village_kit_glow.png"}); j.setdefault("textures", []).append({"sampler": 0, "source": len(j["images"])-1}); m.update(emissiveTexture={"index": len(j["textures"])-1}, emissiveFactor=[1, 1, 1], extensions={**m.get("extensions", {}), "KHR_materials_emissive_strength": {"emissiveStrength": 1.5}}); j["extensionsUsed"] = sorted({*j.get("extensionsUsed", []), "KHR_materials_emissive_strength"})
    t = json.dumps(j, separators=(",", ":")).encode(); t += b" "*(-len(t) % 4); rest = b[20+n:]; open(path, "wb").write(b[:8]+struct.pack("<II", 20+len(t)+len(rest), len(t))+b[16:20]+t+rest)
LAND = {"marsh": "stillmere", "forest": "cedar_deep", "mountain": "eight_vales", "coast": "narrows", "hold": "scrivenhold", "floe": "floe"}
def land(v): return LAND.get(v.split("_")[0], "hollow_plains")
def fix_uri(path):
    """Gli edifici delle altre terre puntano agli atlanti condivisi nella cartella di Hollow Plains."""
    if land(os.path.basename(path)) == "hollow_plains": return
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n])
    for im in j.get("images", []): im["uri"] = "../../hollow_plains/" + im["uri"][3:]
    t = json.dumps(j, separators=(",", ":")).encode(); t += b" "*(-len(t) % 4); rest = b[20+n:]; open(path, "wb").write(b[:8]+struct.pack("<II", 20+len(t)+len(rest), len(t))+b[16:20]+t+rest)
ALL = {**SHOPS, **HOUSES, **STRUCT, **LANDS, **LINKS, **YARDS, **KEEP, **LEVELS, **CEDAR_DEEP, **RUINS, **MARSH, **VALES, **SQUARE, **COAST, **HOLD, **AVENUE, **GORGE, **FLOE, **BAMBOO, **SHRINE, **FARM, **SINK, **HAND, **FLOE_COAST, 'marsh_lamp_post': marsh_lamp_post, 'marsh_gouged_stump': marsh_gouged_stump, 'marsh_reek_vent': marsh_reek_vent, **CITY}; ALL.update(LINEN); ALL.update(RITES); ALL.update(SAWMILL); ALL.update(CEDAR_HOMES); ALL.update(BOATS); ALL.update(EIGHT_LAND); ALL.update(EIGHT_GREEN); ALL.update(EIGHT_EDGE); ALL.update(EIGHT_SIGNS); ALL.update(EIGHT_GOODS); ALL.update(CRAG); ALL.update(FOLK); ALL.update(SCENERY); ALL.update(CHANCERY); ALL.update(ARCHIVE); ALL.update(CANAL204); ALL.update(AQUEDUCT207); ALL.update(GARDENS206); ALL.update(SIGNS); ALL.update(STREET201); ALL.update(MARKS); ALL.update(CAMP); ALL.update(CEDAR_STONES); ALL.update(CRAFTS_MARSH)
LIVED = {k for k in (*SHOPS, *HOUSES, 'elders_hall', 'stables', 'cooperage', 'joinery', 'tithe_barn', *(k for k in LINKS if k.startswith('row_'))) if k not in ('market_hall', 'house_bridge')}   # edifici con oggetti ai muri
SEED_AT = {'marsh_lamp_post': list(ALL).index('marsh_islet_a')}                                     # nato in parallelo agli oggetti della conca: tiene il seme con cui e' stato approvato
# Floe, tavole 173-189 ed estensione: su righe proprie, lontano dalla coda dove gli altri aggiungono pezzi, cosi' non va in conflitto
for part in ("floe_wood.py", "floe_flora.py", "floe_water.py", "floe_ruins.py", "floe_ground.py", "floe_kitchen.py", "floe_tools.py", "floe_furniture.py", "floe_containers.py", "floe_lights.py", "floe_signs.py", "floe_rites.py", "floe_fabrics.py", "floe_shipcave.py", "floe_views.py", "floe_camp_spring.py", "floe_camp_seal.py", "floe_camp_light.py", "floe_shops.py", "floe_corners.py", "floe_walls.py"): exec(compile(open(f"{HERE}/{part}").read(), part, "exec"), globals())
FLOE_LATE = {**FLOE_WOOD, **FLOE_FLORA, **FLOE_WATER, **FLOE_RUINS, **FLOE_GROUND, **FLOE_KITCHEN, **FLOE_TOOLS, **FLOE_FURNITURE, **FLOE_CONTAINERS, **FLOE_LIGHTS, **FLOE_SIGNS, **FLOE_RITES, **FLOE_FABRICS, **FLOE_SHIPCAVE, **FLOE_VIEWS, **FLOE_CAMP_SPRING, **FLOE_CAMP_SEAL, **FLOE_CAMP_LIGHT, **FLOE_SHOPS_PIECES, **FLOE_CORNERS, **FLOE_WALLS}
exec(compile(open(f"{HERE}/coast_props.py").read(), "coast_props.py", "exec"), globals()); ALL.update(PROPS_N)   # oggetti di scena dei Narrows, in coda: i semi degli altri pezzi non cambiano
exec(compile(open(f"{HERE}/story_props.py").read(), "story_props.py", "exec"), globals()); ALL.update(STORY)   # oggetti di storia delle tavole 209-221, sempre in coda
CEDAR_WEST_SEED = len(ALL)   # i nuclei a ovest sono nati subito dopo STORY: tengono quel seme anche se altri entrano prima
exec(compile(open(f"{HERE}/machines.py").read(), "machines.py", "exec"), globals()); ALL.update(MACHINES)   # macchine delle tavole 222-223, con parti mobili
ALL.update(FLORA)
ALL.update(HIVES); ALL.update(HUNT); ALL.update(ROPES); ALL.update(LOFT)                             # i nuclei di Cedar Deep, sempre in coda
AFTER = len(HIVES) + len(HUNT) + len(ROPES) + len(LOFT)
exec(compile(open(f"{HERE}/coast_land.py").read(), "coast_land.py", "exec"), globals()); ALL.update(LAND_N); SEED_AT.update({k: list(ALL).index(k) - len(STORY) - len(MACHINES) - len(FLORA) - AFTER for k in LAND_N})   # paesaggio dei Narrows: tiene il seme con cui e' stato approvato
exec(compile(open(f"{HERE}/coast_rocks.py").read(), "coast_rocks.py", "exec"), globals()); ALL.update(ROCKS_N); SEED_AT.update({k: list(ALL).index(k) - len(FLORA) - AFTER for k in ROCKS_N})   # rocce e sentiero dei Narrows, sempre in coda
DETAIL = {}   # dettagli dei Narrows (PR 668): un file per famiglia, sempre in coda
for _f in sorted(__import__("glob").glob(f"{HERE}/detail_*.py")):
    try: exec(compile(open(_f).read(), os.path.basename(_f), "exec"), globals())
    except Exception as e: print("DETAIL", _f, "non caricato:", repr(e))
ALL.update(DETAIL)
for part in ("cedar_charcoal.py", "cedar_herbalist.py", "cedar_shop_herb.py", "cedar_shop_resin.py", "cedar_shop_whet.py", "cedar_corner_colliers.py", "cedar_corner_spring.py", "cedar_flora_west.py", "cedar_water_steps.py", "cedar_water_weir.py", "cedar_fall.py", "cedar_pool.py"): exec(compile(open(f"{HERE}/{part}").read(), part, "exec"), globals())
CEDAR_WEST = {**CHARCOAL, **HERBALIST, **SHOP_HERB, **SHOP_RESIN, **SHOP_WHET, **CORNER_COLLIERS, **CORNER_SPRING, **FLORA_WEST}   # nuclei di Cedar Deep
ALL.update(CEDAR_WEST); SEED_AT.update({v: CEDAR_WEST_SEED+k for k, v in enumerate(CEDAR_WEST)})
ALL.update(FLOE_LATE)   # la Floe in coda: non sposta i semi degli altri
exec(compile(open(f"{HERE}/eight_zones.py").read(), "eight_zones.py", "exec"), globals())   # Eight Vales, in coda
exec(compile(open(f"{HERE}/coast_terraces.py").read(), "coast_terraces.py", "exec"), globals()); ALL.update(TERRACES)   # terrazze sopra il porto dei Narrows, in coda
exec(compile(open(f"{HERE}/scrivenhold_city.py").read(), "scrivenhold_city.py", "exec"), globals())   # Scrivenhold dalle tavole: parti e registrazione in quel file
exec(compile(open(f"{HERE}/coast_farshore.py").read(), "coast_farshore.py", "exec"), globals()); ALL.update(FARSHORE)   # palafitte e saline dei Narrows, sempre in coda
exec(compile(open(f"{HERE}/west_terraces.py").read(), "west_terraces.py", "exec"), globals()); ALL.update({k: scrivenhold_tuft(f) for k, f in WEST_TERRACES.items()}); BARE.update(WEST_TERRACES)   # gradinate del distretto ovest di Scrivenhold, in coda
exec(compile(open(f"{HERE}/cedar_leat.py").read(), "cedar_leat.py", "exec"), globals()); SEED_AT.update({v: len(ALL) - len(WEST_TERRACES) + i for i, v in enumerate(LEAT)}); ALL.update(LEAT)   # canale di legno della segheria di Cedar Deep: tiene i semi di prima delle gradinate
exec(compile(open(f"{HERE}/lean.py").read(), "lean.py", "exec"), globals())
LATE = {}   # aggiunte per tema: un file late_<tema>.py che riempie LATE; il seme viene dal nome, quindi l'ordine non conta
for _f in sorted(__import__("glob").glob(f"{HERE}/late_*.py")):
    try: exec(compile(open(_f).read(), os.path.basename(_f), "exec"), globals())
    except Exception as e: print("LATE", _f, "non caricato:", repr(e))
ALL.update(LATE); SEED_AT.update({v: __import__("zlib").crc32(v.encode()) % 9973 for v in LATE})
FINE_KIT = {}   # oggetti di scena rifatti da vicino (props_fine/): stesso nome, posto e seme del pezzo che sostituiscono; la collisione resta quella di prima
for _f in ["lib.py"]+sorted(os.path.basename(q) for q in __import__("glob").glob(f"{HERE}/../props_fine/kit_*.py")):
    try: exec(compile(open(f"{HERE}/../props_fine/{_f}").read(), _f, "exec"), globals())
    except Exception as e: print("FINE_KIT", _f, "non caricato:", repr(e))
ALL.update(FINE_KIT)
exec(compile(open(f"{HERE}/bark_limbs.py").read(), "bark_limbs.py", "exec"), globals())   # corteccia vera sugli alberi unici: dopo tutti i pezzi, prima di costruirli
for i, (v, fn) in enumerate(ALL.items()):
    i = SEED_AT.get(v, i)
    if ONLY and v not in ONLY: continue
    os.makedirs(f"{OUT}/{land(v)}/{v}", exist_ok=True)
    for lod in (0, 1, 2):
        C = LodCfg(lod); DOORS.clear(); HANG.clear(); OPEN.clear(); SCARS.clear(); HOLES.clear(); COATS_.clear(); SKIP.clear(); MOVERS.clear(); SAME_TUFTS[0] = v.startswith('forest_'); LOG_END[0] = (1.22, 1.08, .92) if v.startswith('forest_') else None; bark_start(v); mb, boxes = fn(random.Random(900+i*31)); (TALES[v](mb, random.Random(61+i)) if v in TALES else None); hang_up(mb, random.Random(7+i)); finish(mb); nb = line_backs(mb, v); print("FODERA", v, lod, nb) if nb else None; boxes = boxes+(clutter(mb, v, i, boxes[0], sides=(0, 2) if v.startswith('row_') else {'stables': (2, 3), 'joinery': (2,)}.get(v, (0, 1, 2, 3))) if v in LIVED else []); (None if v in FINE_KIT or v in CHANCERY or v in ARCHIVE or v in CANAL204 or v in AQUEDUCT207 or v in GARDENS206 or v in STREET201 or v in BARE or v in BARE else skirt(mb, random.Random(77+i), [q[:2] for q in boxes if len(q) == 2])); tidy(mb); (print('LEAN', v, lod, lean(mb), 'facce mai visibili su', len(mb.f)) if v in LATE and lod < 2 else None); made_ = bark_add(mb, v, lod); o = mb.obj(v+("" if not lod else f"_LOD{lod}"), sc.collection); bark_normals(o, made_); bpy.context.view_layer.update(); assert 'cobbles' in v or v in FINE_KIT or any(p.material_index == 1 for p in o.data.polygons), v
        export(o, f"{OUT}/{land(v)}/{v}/{v}{'' if not lod else f'_LOD{lod}'}.glb"); d = o.dimensions; e = stats.setdefault(v, {"tri": []}); e["tri"].append(tri(o.data)); e.setdefault("check", []).append(check(o.data))
        if lod == 0: e["misure"] = [round(d.x, 1), round(d.y, 1), round(max(c[2] for c in o.bound_box), 1)]
        o.hide_set(True)
        if lod == 0 and MOVERS:                                                                      # coordinate Blender; perno relativo alla parte che la porta
            e["parti"] = []
            for name, pm, pos, axis, kind, lo, hi, parent in MOVERS:
                tidy(pm); pn = f"{v}_part_{name}"; p_ = pm.obj(pn, sc.collection); bpy.context.view_layer.update(); export(p_, f"{OUT}/{land(v)}/{v}/{pn}.glb"); p_.hide_set(True)
                base = next((m[2] for m in MOVERS if m[0] == parent), (0, 0, 0))
                e["parti"].append({"file": pn+".glb", "pos": [round(a-b, 3) for a, b in zip(pos, base)], "asse": axis, "moto": kind, "corsa": [lo, hi], "tri": tri(p_.data), **({"su": parent} if parent else {})})
        if lod == 0 and DOORS:
            e["porte"] = []                                                                       # coordinate Blender: x, y, z e rotazione attorno a Z
            for k, (lf, pos, rot, w, h, *ap) in enumerate(DOORS): dn = f"{v}_door{k+1 if k else ''}"; d_ = lf.obj(dn, sc.collection); bpy.context.view_layer.update(); export(d_, f"{OUT}/{land(v)}/{v}/{dn}.glb"); d_.hide_set(True); e["porte"].append({"file": dn+".glb", "pos": pos, "rot_z": rot, "largh": w, "alt": h, "apri": ap[0] if ap else -70, **({"incl": ap[1]} if len(ap) > 1 else {}), "tri": tri(d_.data)})
    if not boxes: print('EDIFICIO', v, stats[v]); continue
    vs, fs = [], []
    for a, b, *rp in boxes:
        if a == 'mesh': k = len(vs); vs += b; fs += [tuple(k+q for q in f) for f in rp[0]]; continue   # superficie data per intero: 'mesh', vertici, facce
        # rp = quota all'inizio e alla fine della rampa, lungo y o lungo x
        k = len(vs); rot = 0.
        if rp and rp[0] == 'rot': rot = math.radians(rp[1]); rp = rp[2:]                              # scatola girata attorno all'origine: 'rot', gradi, eventuale rampa lungo y
        top = (lambda x, y: b[2]) if not rp else (lambda x, y: rp[x == b[0]]) if len(rp) == 3 else (lambda x, y: rp[y == b[1]])
        vs += [(x*math.cos(rot)-y*math.sin(rot), x*math.sin(rot)+y*math.cos(rot), top(x, y) if up else a[2]) for x in (a[0], b[0]) for y in (a[1], b[1]) for up in (0, 1)]; fs += [tuple(k+q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    me = bpy.data.meshes.new(v+"_col-colonly"); me.from_pydata(vs, [], fs); c = bpy.data.objects.new(v+"_col-colonly", me); sc.collection.objects.link(c); export(c, f"{OUT}/{land(v)}/{v}/{v}_collision.glb", False)
    print("EDIFICIO", v, stats[v])
# Pezzi col modello leggero ricavato da quello ricco (relod.py): rifatti qui, altrimenti il LOD1 tornerebbe con le pietre in altri punti
RELOD = ("castle_keep", "coast_late_lane_gable", "coast_late_lane_loft", "coast_late_lane_long", "coast_lee_altana", "coast_lee_climb", "coast_lee_corner", "coast_lee_long", "coast_lee_long_b", "coast_lee_shop", "coast_lee_steps", "coast_lee_street", "coast_lee_street_gate", "coast_lee_street_rope", "coast_lee_tall", "coast_lee_tall_b", "coast_row_gallery", "coast_row_workshop", "forest_cliff_house", "forest_gallery_house", "forest_great_house", "forest_great_ring_east", "forest_great_ring_hatch", "forest_great_ring_house", "forest_great_ring_west", "forest_great_spiral_11", "forest_great_spiral_6", "forest_great_trestle", "forest_log_giant", "forest_loggers_house", "forest_tool_shed", "hold_barge", "hold_canal_400_bridge", "hold_canal_400_rail_bridge")
again = [f"{OUT}/{land(v)}/{v}" for v in RELOD if v in stats]
if again: __import__("subprocess").run([sys.executable, f"{HERE}/relod.py", *again], check=True)
build_base(ONLY, stats); json.dump(stats, open(f"{OUT}/stats/{ONLY[0] if ONLY else 'tutti'}.json", "w"), indent=1); print("OK", round(time.time()-T0, 1))
