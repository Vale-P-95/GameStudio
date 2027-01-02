## Who throws a shadow by the lanterns of the harbour at dusk, and how heavy it is. When somebody
## moves within reach of a lantern the engine draws all of them again, at every frame.
##
##   godot --headless --path . res://tools/godot/harbour_lanterns.tscn -- <folder> [zona]
## With `zona` it looks at the wider harbour, the one that is played.
## lanterne.json: for each lantern the shapes within reach, with triangles, the heaviest first.
extends Node

const LEVEL := "res://src/levels/narrows_porto/narrows_porto.tscn"
const ZONE := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
const DUSK := "narrows_dusk"
const SETTLE := 30
const KEPT := 40


func _ready() -> void:
	var folder := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(folder)
	var level: NarrowsPorto = (
		load(ZONE if OS.get_cmdline_user_args().has("zona") else LEVEL).instantiate()
	)
	add_child(level)
	level.show_light(DUSK)
	for i in SETTLE:
		await get_tree().process_frame
	var told := {}
	for lamp: OmniLight3D in level.find_children("*", "OmniLight3D", true, false):
		if not lamp.shadow_enabled or not lamp.is_visible_in_tree():
			continue
		var shapes := _within_reach(level, lamp)
		var sum := 0
		for shape: Dictionary in shapes:
			sum += shape["triangoli"]
		var title := "%s %s" % [level.get_path_to(lamp), lamp.global_position.snappedf(0.1)]
		told[title] = {"triangoli": sum, "forme": shapes.size(), "peggiori": shapes.slice(0, KEPT)}
		print("LANTERNA|%s|%d|%d" % [title, shapes.size(), sum])
	var file := FileAccess.open(folder.path_join("lanterne.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(told, "\t"))
	get_tree().quit()


static func _within_reach(level: Node, lamp: OmniLight3D) -> Array[Dictionary]:
	var shapes: Array[Dictionary] = []
	for drawn: GeometryInstance3D in level.find_children("*", "GeometryInstance3D", true, false):
		if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			continue
		if not drawn.is_visible_in_tree() or not drawn.layers & lamp.shadow_caster_mask:
			continue
		var box := drawn.global_transform * drawn.get_aabb()
		var near := lamp.global_position.clamp(box.position, box.end)
		if near.distance_to(lamp.global_position) > lamp.omni_range:
			continue
		var shape := {
			"nome": str(level.get_path_to(drawn)),
			"triangoli": _triangles(drawn),
			"da": drawn.visibility_range_begin,
			"a": drawn.visibility_range_end,
			"strati": drawn.layers,
			"solo_ombra":
			drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY,
		}
		shapes.append(shape)
	shapes.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.triangoli > b.triangoli)
	return shapes


static func _triangles(drawn: GeometryInstance3D) -> int:
	var mesh: Mesh = null
	var copies := 1
	if drawn is MeshInstance3D:
		mesh = (drawn as MeshInstance3D).mesh
	elif drawn is MultiMeshInstance3D and (drawn as MultiMeshInstance3D).multimesh != null:
		var many := (drawn as MultiMeshInstance3D).multimesh
		mesh = many.mesh
		copies = many.instance_count
	if mesh == null:
		return 0
	var sum := 0
	for i in mesh.get_surface_count():
		if mesh is ArrayMesh:
			var points := (mesh as ArrayMesh).surface_get_array_index_len(i)
			sum += (points if points > 0 else (mesh as ArrayMesh).surface_get_array_len(i)) / 3
		else:
			var arrays := mesh.surface_get_arrays(i)
			sum += (arrays[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	return sum * copies
