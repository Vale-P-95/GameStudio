## Writes every surface one sees in the harbour, as it stands in the scene: the three corners of
## each triangle (surfaces.bin, float32) and the name, material and number of corners of each mesh
## (surfaces.json). Plants, water and far copies are left out, as in
## PlantedGround; the bed of the sea is there.
## Read by vuoti.py and raccordi.py in tools/blender/narrows_porto/zone, which look for gaps in the
## ground and close them.
##
##   godot --headless --path . res://tools/godot/harbour_surfaces.tscn -- <folder>
extends Node

## By path: tools/ has a .gdignore, so its class names are unknown to the game.
const PlantedGround := preload("res://tools/godot/planted_ground.gd")
const LEVEL := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
## The bottom of the sea, which the sea lays by itself: the cliffs must reach it.
const BED := &"Bed"


func _ready() -> void:
	var folder := OS.get_cmdline_user_args()[0]
	var level: NarrowsPorto = (load(LEVEL) as PackedScene).instantiate()
	level.with_player = false
	add_child(level)
	await get_tree().process_frame
	var out := FileAccess.open(folder.path_join("surfaces.bin"), FileAccess.WRITE)
	var about: Array[Dictionary] = []
	for drawn: MeshInstance3D in level.find_children("*", "MeshInstance3D", true, false):
		if drawn.name != BED and not PlantedGround.is_ground(drawn, level):
			continue
		for i in drawn.mesh.get_surface_count():
			var corners := _corners(drawn.mesh, i)
			if corners.is_empty():
				continue
			out.store_buffer((drawn.global_transform * corners).to_byte_array())
			var worn := drawn.get_active_material(i)
			(
				about
				. append(
					{
						"name": "%s/%s" % [drawn.get_parent().name, drawn.name],
						"path": String(level.get_path_to(drawn)),
						"material": worn.resource_path.get_file() if worn != null else "",
						"corners": corners.size(),
					}
				)
			)
	out.close()
	var file := FileAccess.open(folder.path_join("surfaces.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(about))
	print("superfici: ", about.size())
	get_tree().quit()


func _corners(mesh: Mesh, surface: int) -> PackedVector3Array:
	var arrays := mesh.surface_get_arrays(surface)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	if arrays[Mesh.ARRAY_INDEX] == null:
		return points
	var corners: PackedVector3Array = []
	for index: int in arrays[Mesh.ARRAY_INDEX]:
		corners.append(points[index])
	return corners
