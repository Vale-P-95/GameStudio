## The Landing set pieces (pier, tower, boats) from a JSON file. Entries use their glb when it
## exists and a box placeholder otherwise, so refined models drop in without code changes.
class_name LandingSet
extends RefCounted


## Builds the set under `world` from the JSON at `path`; does nothing when the file is missing.
static func build(world: StillmereWorld, path: String) -> void:
	if not FileAccess.file_exists(path):
		return
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var root := Node3D.new()
	root.name = "LandingSet"
	world.add_child(root)
	_build_pier(world, root, data["pier"])
	for entry: Dictionary in data["props"]:
		var x := float(entry["x"])
		var z := float(entry["z"])
		var c: Array = entry["collider"]
		var prop := world._add_prop(
			root,
			String(entry["id"]),
			String(entry["glb"]),
			Vector3(x, world.height_at(x, z), z),
			float(entry["yaw_degrees"]),
			Vector3(float(c[0]), float(c[1]), float(c[2])),
			true
		)
		# The tower base is modelled upright; the lean is given in the scene.
		prop.rotation_degrees.z = float(entry.get("tilt_degrees", 0.0))


static func _build_pier(world: StillmereWorld, root: Node3D, pier: Dictionary) -> void:
	var size_a: Array = pier["module_size"]
	var module := Vector3(float(size_a[0]), float(size_a[1]), float(size_a[2]))
	var start := world.layout.poi_position(String(pier["from_poi"]))
	var yaw := deg_to_rad(float(pier["yaw_degrees"]))
	var step := Vector3(sin(yaw), 0.0, cos(yaw)) * module.x
	for i in int(pier["modules"]):
		var pos := start + step * (float(i) + 0.5)
		pos.y = float(pier["deck_y"]) - module.y * 0.5
		var glb := String(pier["glb"])
		if ResourceLoader.exists(glb):
			# The refined module stands on the ground (posts below the deck) and carries its own
			# collider up to the deck.
			var base := Vector3(pos.x, 0.0, pos.z)
			var collider := Vector3(module.x, float(pier["deck_y"]), module.z)
			world._add_prop(root, "PierModule%d" % i, glb, base, rad_to_deg(yaw), collider, true)
			continue
		var body := world._add_solid(root, "PierModule%d" % i, pos, module, Color(0.55, 0.4, 0.28))
		body.rotation.y = yaw
