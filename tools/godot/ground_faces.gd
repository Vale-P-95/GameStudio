## Writes every surface of the harbour on which something may grow, as triangles in the world, for
## tools/blender/narrows_porto_verde/semina_scogliera.py: suolo.bin and suolo.json in the folder.
##
##   godot --headless --path . res://tools/godot/ground_faces.tscn -- <folder>
extends Node

## By path: tools/ has a .gdignore, so its class names are unknown to the game.
const PlantedGround := preload("res://tools/godot/planted_ground.gd")
const LEVEL := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"


func _ready() -> void:
	var folder := OS.get_cmdline_user_args()[0]
	var level: NarrowsPorto = (load(LEVEL) as PackedScene).instantiate()
	level.with_player = false
	add_child(level)
	await get_tree().process_frame
	var told: Array[Dictionary] = []
	var file := FileAccess.open(folder.path_join("suolo.bin"), FileAccess.WRITE)
	for drawn: MeshInstance3D in level.find_children("*", "MeshInstance3D", true, false):
		if not PlantedGround.is_ground(drawn, level):
			continue
		for surface in drawn.mesh.get_surface_count():
			var arrays := drawn.mesh.surface_get_arrays(surface)
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var turns: Variant = arrays[Mesh.ARRAY_INDEX]
			var index := PackedInt32Array(range(points.size()))
			if turns != null:
				index = turns
			var worn := drawn.get_active_material(surface)
			(
				told
				. append(
					{
						"name": "%s/%s" % [drawn.get_parent().name, drawn.name],
						"material": worn.resource_path.get_file() if worn else "",
						"points": points.size(),
						"index": index.size(),
						"path": _path_of(drawn, arrays, file, points, index),
					}
				)
			)
	file.close()
	var list := FileAccess.open(folder.path_join("suolo.json"), FileAccess.WRITE)
	list.store_string(JSON.stringify(told))
	list.close()
	print("superfici scritte: ", told.size())
	get_tree().quit()


## Writes one surface; of a meadow also how much each point is trodden (the red of its colour).
func _path_of(
	drawn: MeshInstance3D,
	arrays: Array,
	file: FileAccess,
	points: PackedVector3Array,
	index: PackedInt32Array
) -> int:
	var trodden := PackedFloat32Array()
	var tints: Variant = arrays[Mesh.ARRAY_COLOR]
	if tints != null and String(drawn.name).begins_with("prato"):
		for tint: Color in tints:
			trodden.append(tint.r)
	file.store_buffer((drawn.global_transform * points).to_byte_array())
	file.store_buffer(index.to_byte_array())
	file.store_buffer(trodden.to_byte_array())
	return trodden.size()
