## Modules that give Stillmere its height levels (bridge, stairs, retaining walls, walkway),
## placed from the JSON written by design/levels/stillmere/gen_layout.py.
class_name StillmereLevels
extends RefCounted

## Village goods: the ground around them is trodden bare, so the tall grass does not hide them.
## The value is the length of the bare strip, along the width of the piece.
const YARDS: Dictionary[String, float] = {
	"marsh_wattle": 4.0,
	"marsh_stone_cairn": 1.8,
	"marsh_tether_stump": 1.8,
	"marsh_marker_stakes": 2.2,
	"marsh_post_notched": 1.4,
	"marsh_old_posts": 2.6,
	"marsh_peat_hut": 6.5,
	"marsh_round_hut": 4.5,
	"marsh_peat_stack": 2.0,
	"marsh_eel_rack": 1.6,
	"marsh_fish_stall": 1.8,
	"marsh_cook_pot": 0.8,
	"marsh_pantry": 0.8,
	"marsh_tool_rack": 1.4,
	"marsh_work_bench": 1.0,
	"marsh_barrel_table": 1.4,
	"marsh_herb_stand": 0.8,
	"marsh_cradle": 1.4,
	"marsh_chest": 0.6,
	"marsh_basket_stack": 1.0,
	"marsh_backpack": 0.4,
	"marsh_net_frame": 1.8,
	"marsh_cloak_stand": 0.4,
	"marsh_drying_line": 2.6,
	"marsh_rugs": 1.6,
	"marsh_shop_fish": 5.0,
	"marsh_shop_weaver": 5.0,
	"marsh_shop_boatyard": 5.5,
	"marsh_shop_candles": 5.0,
	"marsh_corner_reedshelter": 4.5,
}
const DIR := "res://assets/art/3d/environments/stillmere/"
## The alders of the kit give way to those of the marsh (TreeLibrary).
const ALDER_PIECE := "stillmere_alder_a"
const ALDER := {
	"model": ["tree_alder_a", "tree_alder_b", "tree_alder_lean_a"],
	"atlas": "alder",
	"lod_ends": [32.0, 90.0],
	"visible_to": 560.0,
}
## Goods whose kit has no collision mesh: a box as large as the model stops Wren.
const BOXED: Array[String] = ["marsh_backpack", "marsh_pantry"]
## Flat or leafy pieces Wren walks over, whatever the data ask.
const WALKED_OVER: Array[String] = [
	"marsh_loosestrife",
	"marsh_rugs",
	"marsh_moss_mound",
	"marsh_kit_mudshoes",
	"marsh_fever_reeds_a",
	"marsh_fever_reeds_b",
	"marsh_tuft_cattail",
	"marsh_tuft_cottongrass",
	"marsh_tuft_iris",
	"marsh_tuft_marigold",
]
## Solid stem of those alders at scale 1, in metres.
const ALDER_TRUNK_RADIUS := 0.4
const ALDER_TRUNK_HEIGHT := 4.0
## Distance in metres at which each level of detail takes over.
const LOD_RANGES: Array[float] = [0.0, 45.0, 120.0]
## Metres around a module, and around a house or a tower, where no plant grows.
const CLEAR_MODULE := 3.0
const CLEAR_HOUSE := 6.0
## The low walls of the shrine are mossy: rocks and ferns grow right against them (concept 03).
const CLEAR_WALL: Dictionary[String, float] = {
	"marsh_peat_hut": 7.0,
	"marsh_round_hut": 5.0,
	"marsh_peat_stack": 2.6,
	"marsh_bell_tower": 5.0,
	"marsh_eel_rack": 3.0,
	"marsh_fish_stall": 4.0,
	"marsh_cook_pot": 3.4,
	"marsh_pantry": 2.6,
	"marsh_tool_rack": 2.8,
	"marsh_work_bench": 2.8,
	"marsh_barrel_table": 3.2,
	"marsh_herb_stand": 2.8,
	"marsh_cradle": 3.0,
	"marsh_chest": 2.4,
	"marsh_basket_stack": 2.6,
	"marsh_backpack": 2.0,
	"marsh_net_frame": 3.0,
	"marsh_cloak_stand": 2.2,
	"marsh_drying_line": 3.2,
	"marsh_rugs": 3.0,
	"marsh_lamp_hanging": 1.0,
	"marsh_lamp_crook": 1.2,
	"marsh_candle_raft": 0.6,
	"marsh_fire_bowl": 1.6,
	"marsh_post_notched": 0.8,
	"marsh_heron_totem": 1.2,
	"marsh_shell_chime": 1.0,
	"marsh_marker_stakes": 0.9,
	"marsh_tether_stump": 1.2,
	"marsh_offering_basket": 1.0,
	"marsh_offering_boats": 1.0,
	"marsh_offering_box": 1.4,
	"marsh_stone_cairn": 1.2,
	"marsh_wish_willow": 1.4,
	"marsh_retain_250": 1.2,
	"marsh_crag": 3.6,
	"marsh_step_slabs": 1.8,
	"marsh_peat_bank": 3.0,
	"marsh_menhir": 2.2,
	"marsh_stump_hollow": 2.2,
	"marsh_log_bridge": 2.4,
	"marsh_snag": 1.8,
	"marsh_loosestrife": 0.8,
	"marsh_fungus_log": 2.0,
	"marsh_weir": 1.4,
	"marsh_arch_ruin": 3.0,
	"marsh_sunk_roof": 3.0,
	"marsh_hull_ribs": 3.0,
	"marsh_old_posts": 1.4,
	"marsh_sluice": 1.8,
	"marsh_reed_mat": 2.2,
	"marsh_wattle": 1.6,
	"marsh_path_litter": 2.0,
	"marsh_shop_fish": 6.0,
	"marsh_shop_weaver": 6.0,
	"marsh_shop_boatyard": 6.5,
	"marsh_shop_candles": 6.0,
	"marsh_corner_understilt": 8.0,
	"marsh_corner_shrine": 6.0,
	"marsh_corner_reedshelter": 6.0,
	"marsh_kit_spears": 2.0,
	"marsh_kit_peat": 2.0,
	"marsh_kit_reedcut": 1.6,
	"marsh_kit_netmend": 1.6,
	"marsh_kit_lantern": 1.2,
	"marsh_kit_mooring": 1.2,
	"marsh_kit_mudshoes": 1.2,
	"marsh_mod_peatwall": 1.6,
	"marsh_mod_wovenfence": 1.6,
	"marsh_mod_reedfence": 1.6,
	"marsh_mod_wattlewall": 1.8,
	"marsh_mod_stonebase": 2.0,
}
## Distance where the small scenery pieces stop being drawn; the ones left out read from afar.
const SEEN_UNTIL: Dictionary[String, float] = {
	"marsh_peat_hut": 320,
	"marsh_round_hut": 300,
	"marsh_peat_stack": 160,
	"marsh_bell_tower": 700,
	"marsh_eel_rack": 140,
	"marsh_fish_stall": 200,
	"marsh_cook_pot": 130,
	"marsh_pantry": 90,
	"marsh_tool_rack": 130,
	"marsh_work_bench": 90,
	"marsh_barrel_table": 130,
	"marsh_herb_stand": 140,
	"marsh_cradle": 130,
	"marsh_chest": 100,
	"marsh_basket_stack": 100,
	"marsh_backpack": 80,
	"marsh_net_frame": 160,
	"marsh_cloak_stand": 120,
	"marsh_drying_line": 160,
	"marsh_rugs": 80,
	"marsh_lamp_crook": 130,
	"marsh_candle_raft": 110,
	"marsh_fire_bowl": 170,
	"marsh_post_notched": 170,
	"marsh_shell_chime": 150,
	"marsh_marker_stakes": 170,
	"marsh_tether_stump": 130,
	"marsh_offering_basket": 120,
	"marsh_offering_boats": 100,
	"marsh_offering_box": 110,
	"marsh_stone_cairn": 130,
	"marsh_step_slabs": 140,
	"marsh_stump_hollow": 150,
	"marsh_loosestrife": 120,
	"marsh_fungus_log": 110,
	"marsh_weir": 150,
	"marsh_reed_mat": 120,
	"marsh_wattle": 130,
	"marsh_path_litter": 100,
	"marsh_peat_bank": 190,
	"marsh_log_bridge": 190,
	"marsh_old_posts": 190,
	"marsh_hull_ribs": 220,
	"marsh_sluice": 220,
	"marsh_shop_fish": 300,
	"marsh_shop_weaver": 300,
	"marsh_shop_boatyard": 300,
	"marsh_shop_candles": 300,
	"marsh_corner_understilt": 300,
	"marsh_corner_shrine": 280,
	"marsh_corner_reedshelter": 220,
	"marsh_kit_spears": 110,
	"marsh_kit_peat": 110,
	"marsh_kit_reedcut": 80,
	"marsh_kit_netmend": 80,
	"marsh_kit_lantern": 90,
	"marsh_kit_mooring": 70,
	"marsh_kit_mudshoes": 55,
	"marsh_tuft_cattail": 110,
	"marsh_tuft_iris": 90,
	"marsh_tuft_marigold": 70,
	"marsh_tuft_cottongrass": 90,
	"marsh_moss_mound": 80,
	"marsh_fungus_stump": 100,
	"marsh_dead_snag2": 220,
	"marsh_fallen_log2": 120,
	"marsh_mod_plankwall": 140,
	"marsh_mod_wattlewall": 140,
	"marsh_mod_reedfence": 140,
	"marsh_mod_wovenfence": 120,
	"marsh_mod_peatwall": 120,
	"marsh_mod_stonebase": 120,
	"marsh_mod_ropedeck": 140,
}
## Length in metres of the modules people walk on, laid along their local Z.
const DECKS: Dictionary[String, float] = {
	"marsh_pier_4": 4.0,
	"marsh_pier_4_b": 4.0,
	"marsh_pier_end": 4.0,
	"marsh_pier_nets": 4.0,
	"marsh_jetty_narrow": 4.0,
	"marsh_catwalk_6": 6.0,
}
## Mouth of the flue of the houses that keep a fire lit, in the metres of their model; smoke
## rises from it (concept 05).
const CHIMNEYS: Dictionary[String, Vector3] = {
	"marsh_house_two": Vector3(1.35, 9.62, -0.75),
	"marsh_boat_house": Vector3(1.55, 7.15, -0.35),
	"marsh_smokehouse": Vector3(-0.98, 11.3, 0.03),
}
## Width of a puff at the mouth of a house chimney (m).
const SMOKE_SIZE := 0.5
## Distance beyond which the smoke of the village is not drawn (m).
const SMOKE_RANGE := 90.0
## Rooms behind the doors of the houses.
const ROOMS_PATH := "res://src/levels/stillmere/data/stillmere_rooms.json"
## Farthest a house may stand from the place its rooms are listed at (m).
const SAME_HOUSE := 1.0


## Builds the pieces under `world`; does nothing when the file is missing.
static func build(world: StillmereWorld, path: String) -> void:
	if not FileAccess.file_exists(path):
		return
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var root := Node3D.new()
	root.name = "Levels"
	world.add_child(root)
	var rooms: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROOMS_PATH))
	for entry: Dictionary in data["pieces"]:
		var piece := _build_piece(entry)
		var ways := door_ways(entry, rooms)
		if not ways.is_empty():
			piece.set_meta(&"doors", ways)
		root.add_child(piece)


## The houses under `world` that have furnished rooms, each with its doors in meta "doors".
static func furnished(world: Node3D) -> Array[Node3D]:
	var found: Array[Node3D] = []
	var root := world.get_node_or_null("Levels")
	if root == null:
		return found
	for piece in root.get_children():
		if piece.has_meta(&"doors"):
			found.append(piece as Node3D)
	return found


## Door entries of a placed piece as InteriorVisits wants them, from the list of the `rooms`
## file; empty when the house stays shut.
static func door_ways(entry: Dictionary, rooms: Dictionary) -> Array:
	var spot := Vector2(float(entry["x"]), float(entry["z"]))
	for house: Dictionary in rooms["houses"]:
		var here := Vector2(float(house["x"]), float(house["z"]))
		if house["piece"] != entry["piece"] or here.distance_to(spot) > SAME_HOUSE:
			continue
		var leaves: Array = rooms["leaves"][entry["piece"]]
		var size := size_of(entry)
		var ways := []
		for i in (house["rooms"] as Array).size():
			var door: Dictionary = entry["doors"][i]
			var way := {
				"at":
				[float(door["x"]) * size.x, float(door["y"]) * size.y, float(door["z"]) * size.z],
				"yaw": door["yaw"],
				"width": float(leaves[i]["width"]) * size.x,
				"step": float(leaves[i]["step"]) * size.x,
				"room": house["rooms"][i],
			}
			if leaves[i].has("view"):
				way["view"] = leaves[i]["view"]
			ways.append(way)
		return ways
	return []


## Scale of a placed piece: `sy` is its height, `wide` its plan (the houses with rooms are
## larger than the kit, so that Wren has space inside).
static func size_of(entry: Dictionary) -> Vector3:
	var wide := float(entry.get("wide", 1.0))
	return Vector3(wide, float(entry["sy"]), wide)


## One solid module with its levels of detail, standing at the local origin.
static func single(piece: String) -> StaticBody3D:
	var entry := {
		"piece": piece, "x": 0, "y": 0, "z": 0, "yaw": 0, "sy": 1, "lift": 0, "solid": true
	}
	return _build_piece(entry)


## Discs [x, z, radius] that the dressing keeps free around the pieces of `path`.
static func footprints(path: String) -> Array:
	var discs := []
	if not FileAccess.file_exists(path):
		return discs
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	for entry: Dictionary in data["pieces"]:
		var piece := String(entry["piece"])
		var wide := "house" in piece or "tower" in piece
		var clear := CLEAR_HOUSE * size_of(entry).x if wide else CLEAR_MODULE
		discs.append([entry["x"], entry["z"], CLEAR_WALL.get(piece, clear)])
	return discs


## Middle lines [[x, z], [x, z]] of the decks of `path`: no blade may grow under their planks.
static func deck_lines(path: String) -> Array:
	var lines := []
	if not FileAccess.file_exists(path):
		return lines
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	for entry: Dictionary in data["pieces"]:
		var length: float = DECKS.get(String(entry["piece"]), 0.0)
		if length > 0.0:
			var half := Vector2(0.0, length * 0.5).rotated(-deg_to_rad(float(entry["yaw"])))
			var at := Vector2(float(entry["x"]), float(entry["z"]))
			lines.append([[at.x - half.x, at.y - half.y], [at.x + half.x, at.y + half.y]])
	return lines


## Strips of trodden ground beside the village goods, along the width of each piece.
static func yard_lines(path: String) -> Array:
	var lines := []
	if not FileAccess.file_exists(path):
		return lines
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	for entry: Dictionary in data["pieces"]:
		var length: float = YARDS.get(String(entry["piece"]), 0.0)
		if length > 0.0:
			var half := Vector2(length * 0.5, 0.0).rotated(-deg_to_rad(float(entry["yaw"])))
			var at := Vector2(float(entry["x"]), float(entry["z"]))
			lines.append([[at.x - half.x, at.y - half.y], [at.x + half.x, at.y + half.y]])
	return lines


static func _build_piece(entry: Dictionary) -> Node3D:
	var piece := String(entry["piece"])
	if piece == ALDER_PIECE:
		return _build_alder(entry)
	var body := StaticBody3D.new()
	body.name = piece
	body.set_meta(&"floor", piece)
	body.collision_layer = StillmereWorld.LAYER_WORLD
	body.position = Vector3(float(entry["x"]), float(entry["y"]), float(entry["z"]))
	body.rotation_degrees = Vector3(float(entry.get("pitch", 0.0)), float(entry["yaw"]), 0.0)
	body.rotation_degrees += PropVariety.turn_at(piece, body.position)
	var scale := size_of(entry) * PropVariety.size_at(piece, body.position)
	var parts: Array = []
	for level in LOD_RANGES.size():
		var suffix := "" if level == 0 else "_LOD%d" % level
		var model := _instance(piece, suffix)
		if model == null:
			continue
		model.scale = scale
		# Lifts the look without moving the collision (stone treads over their ramp).
		model.position.y = float(entry["lift"])
		for node in model.find_children("*", "MeshInstance3D", true, false):
			var mesh := node as MeshInstance3D
			KitLibrary.dress(mesh.mesh, piece)
			mesh.visibility_range_begin = LOD_RANGES[level]
			parts.append(mesh)
			if level + 1 < LOD_RANGES.size():
				mesh.visibility_range_end = LOD_RANGES[level + 1]
			else:
				mesh.visibility_range_end = SEEN_UNTIL.get(piece, 0.0)
			if level == 0:
				mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif level == 1:
				# Near the eye too the shadow comes from here: the sun draws it up to four times.
				var shade := mesh.duplicate() as MeshInstance3D
				shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				shade.visibility_range_begin = 0.0
				shade.visibility_range_end = LOD_RANGES[1]
				mesh.get_parent().add_child(shade)
				parts.append(shade)
		body.add_child(model)
	LodBounds.share(body, parts)
	for door: Dictionary in entry.get("doors", []):
		var leaf := _instance(
			piece, "_" + String(door["file"]).get_basename().get_slice(piece + "_", 1)
		)
		if leaf != null:
			leaf.position = Vector3(float(door["x"]), float(door["y"]), float(door["z"])) * scale
			leaf.rotation_degrees.y = float(door["yaw"])
			leaf.scale = scale
			for node in leaf.find_children("*", "MeshInstance3D", true, false):
				KitLibrary.dress((node as MeshInstance3D).mesh, piece)
			body.add_child(leaf)
	var stops: bool = bool(entry["solid"]) and not WALKED_OVER.has(piece)
	if stops and BOXED.has(piece):
		_add_box(body)
		stops = false
	var solid := _instance(piece, "_collision") if stops else null
	if solid != null:
		# The "-colonly" suffix makes the importer turn the mesh into a ready collision shape.
		for node in solid.find_children("*", "CollisionShape3D", true, false):
			var shape := CollisionShape3D.new()
			shape.shape = (node as CollisionShape3D).shape
			shape.transform = (
				Transform3D(Basis.from_scale(scale), Vector3.ZERO) * _local_to(node, solid)
			)
			body.add_child(shape)
		solid.free()
	KitExtras.add(body, piece, scale)
	PropVariety.weather(body, piece, body.position)
	if CHIMNEYS.has(piece):
		var smoke := ChimneySmoke.new()
		smoke.position = CHIMNEYS[piece] * scale
		smoke.size = SMOKE_SIZE
		smoke.ready.connect(smoke.set.bind(&"visibility_range_end", SMOKE_RANGE))
		body.add_child(smoke)
	return body


## One box around the meshes already under `body`.
static func _add_box(body: StaticBody3D) -> void:
	var around := AABB()
	for node in body.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		var part := _local_to(mesh, body) * mesh.mesh.get_aabb()
		around = part if around.size == Vector3.ZERO else around.merge(part)
	if around.size == Vector3.ZERO:
		return
	var box := BoxShape3D.new()
	box.size = around.size
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = around.get_center()
	body.add_child(shape)


## An alder of the marsh in place of the round crown of the kit, picked by where it stands.
static func _build_alder(entry: Dictionary) -> Node3D:
	var foot := Vector3(float(entry["x"]), float(entry["y"]), float(entry["z"]))
	var variant := absi(hash(foot))
	var grow := float(entry["sy"]) * (0.8 + 0.3 * float(variant % 100) / 100.0)
	var turn := Basis(Vector3.UP, deg_to_rad(float(entry["yaw"])))
	var spec := ALDER.duplicate()
	spec["scale"] = grow
	var tree := TreeLibrary.build(spec, Transform3D(turn, foot), variant)
	tree.name = ALDER_PIECE
	if bool(entry.get("solid", false)):
		tree.add_child(_alder_trunk())
	return tree


## Solid stem of a hand-placed alder, in the tree's own frame: the tree carries the scale.
static func _alder_trunk() -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = "Trunk"
	body.collision_layer = StillmereWorld.LAYER_WORLD
	var cylinder := CylinderShape3D.new()
	cylinder.radius = ALDER_TRUNK_RADIUS
	cylinder.height = ALDER_TRUNK_HEIGHT
	var shape := CollisionShape3D.new()
	shape.shape = cylinder
	shape.position = Vector3.UP * ALDER_TRUNK_HEIGHT * 0.5
	body.add_child(shape)
	return body


static func _instance(piece: String, suffix: String) -> Node3D:
	var path := "%s%s/%s%s.glb" % [DIR, piece, piece, suffix]
	if not ResourceLoader.exists(path):
		push_warning("StillmereLevels: missing %s" % path)
		return null
	return (load(path) as PackedScene).instantiate()


## Transform of `node` relative to `root`, without needing the scene tree.
static func _local_to(node: Node3D, root: Node3D) -> Transform3D:
	var out := node.transform
	var parent := node.get_parent()
	while parent != root and parent is Node3D:
		out = (parent as Node3D).transform * out
		parent = parent.get_parent()
	return out


## Path vertices; ground paths are resampled so ribbons follow slopes instead of cutting them.
## Boardwalks keep their own vertices: each segment is one straight deck.
static func path_points(info: Dictionary) -> PackedVector2Array:
	var out := PackedVector2Array()
	var step := 0.0 if info["kind"] == "boardwalk" else 2.0
	var pts: Array = info["pts"]
	for i in pts.size():
		var here := Vector2(float(pts[i][0]), float(pts[i][1]))
		if i > 0 and step > 0.0:
			var from := out[out.size() - 1]
			var count := ceili(from.distance_to(here) / step)
			for k in range(1, count):
				out.append(from.lerp(here, float(k) / count))
		out.append(here)
	return out
