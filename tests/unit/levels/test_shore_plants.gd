## Plants in the cracks of the harbour wall: every one has its mesh, at every distance.
extends GdUnitTestSuite

const LIBRARY := "res://assets/art/environments/narrows_riva/piante_muro.glb"
const PLANTING := "res://src/levels/narrows_porto/riva/tide_corner_plants.tres"


func _library_names(path := LIBRARY) -> PackedStringArray:
	var built := (load(path) as PackedScene).instantiate()
	var names := PackedStringArray()
	for found: Node in built.find_children("*", "MeshInstance3D", true, false):
		names.append(String(found.name))
	built.free()
	return names


func test_every_plant_has_a_place() -> void:
	var planting := load(PLANTING) as ShorePlanting
	assert_int(planting.places.size()).is_equal(planting.kinds.size())
	assert_int(planting.kinds.size()).is_greater(0)


func test_every_plant_has_all_its_levels() -> void:
	var names := _library_names()
	for kind in (load(PLANTING) as ShorePlanting).kinds:
		for level in ShorePlants.LEVELS:
			assert_array(names).contains(["%s_l%d" % [kind, level]])


func test_cliff_and_rocks_have_all_their_levels() -> void:
	for path in ["piante_rupe", "rocce_rupe"]:
		var names := _library_names("res://assets/art/environments/narrows_riva/%s.glb" % path)
		assert_int(names.size()).is_greater(0)
		for found in names:
			for level in ShorePlants.LEVELS:
				assert_array(names).contains([found.left(-1) + str(level)])


func test_the_leaves_of_the_cliff_come_cut_from_the_import() -> void:
	var path := "res://assets/art/environments/narrows_riva/piante_rupe.glb"
	var built: Node = auto_free((load(path) as PackedScene).instantiate())
	var cut := 0
	for found: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		if found.mesh.has_meta(ShorePlants.LeafTrim.DRAWN):
			cut += 1
	assert_int(cut).is_greater(0)


func test_no_gap_between_levels() -> void:
	var until: PackedFloat32Array = [6.0, 18.0, 70.0]
	for level in ShorePlants.LEVELS - 1:
		var near := TideCorner.level_range(level, until)
		var far := TideCorner.level_range(level + 1, until)
		assert_float(near.y).is_greater(far.x)
