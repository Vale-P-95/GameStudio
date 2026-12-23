## Modules that give Stillmere its height levels (bridge, stairs, retaining walls, walkway),
## placed from the JSON written by design/levels/stillmere/gen_layout.py.
class_name StillmereLevels
extends RefCounted

const DIR := "res://assets/art/3d/environments/stillmere/"
## The alders of the kit give way to those of the marsh (TreeLibrary).
const ALDER_PIECE := "stillmere_alder_a"
const ALDER := {
	"model": ["tree_alder_a", "tree_alder_b", "tree_alder_lean_a"],
	"atlas": "alder",
	"lod_ends": [32.0, 90.0],
	"visible_to": 560.0,
}
## Distance in metres at which each level of detail takes over.
const LOD_RANGES: Array[float] = [0.0, 45.0, 120.0]
## Metres around a module, and around a house or a tower, where no plant grows.
const CLEAR_MODULE := 3.0
const CLEAR_HOUSE := 6.0
## Length in metres of the modules people walk on, laid along their local Z.
const DECKS: Dictionary[String, float] = {
	"marsh_pier_4": 4.0,
	"marsh_pier_4_b": 4.0,
	"marsh_pier_end": 4.0,
	"marsh_catwalk_6": 6.0,
}


## Builds the pieces under `world`; does nothing when the file is missing.
static func build(world: StillmereWorld, path: String) -> void:
	if not FileAccess.file_exists(path):
		return
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var root := Node3D.new()
	root.name = "Levels"
	world.add_child(root)
	for entry: Dictionary in data["pieces"]:
		root.add_child(_build_piece(entry))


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
		discs.append([entry["x"], entry["z"], CLEAR_HOUSE if wide else CLEAR_MODULE])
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
	var scale := Vector3(1.0, float(entry["sy"]), 1.0)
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
			mesh.visibility_range_begin = LOD_RANGES[level]
			parts.append(mesh)
			if level + 1 < LOD_RANGES.size():
				mesh.visibility_range_end = LOD_RANGES[level + 1]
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
			leaf.position = Vector3(float(door["x"]), float(door["y"]), float(door["z"]))
			leaf.rotation_degrees.y = float(door["yaw"])
			body.add_child(leaf)
	var solid := _instance(piece, "_collision") if bool(entry["solid"]) else null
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
	KitExtras.add(body, piece)
	return body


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
	return tree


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
