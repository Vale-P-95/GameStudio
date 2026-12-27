## Boulders shaped by nature wear a rock of the library, not the masonry of the building atlas
## (KitLibrary.NATURAL_ROCKS).
extends GdUnitTestSuite


func test_every_level_of_a_natural_rock_wears_the_library() -> void:
	for piece: String in KitLibrary.NATURAL_ROCKS:
		for level in KitLibrary.LOD_SUFFIXES.size():
			var rock := _rock(KitLibrary.mesh(piece, level))
			assert_object(rock).override_failure_message(piece).is_not_null()
			assert_float(rock.get_shader_parameter("library_share")).is_equal(1.0)


func test_what_is_tied_to_a_rock_keeps_the_kit() -> void:
	# The crag carries a cross of poles.
	var mesh := KitLibrary.mesh("marsh_crag", 0)
	var kit := 0
	for i in mesh.get_surface_count():
		var paint := mesh.surface_get_material(i)
		if paint != null and paint.resource_name == KitLibrary.SOLID_MATERIAL:
			kit += int((paint as ShaderMaterial).shader != LandDressing.STONE_SHADER)
	assert_int(kit).is_equal(1)


func test_rocks_of_a_land_share_one_material() -> void:
	var crag := KitLibrary.mesh("marsh_crag", 0)
	var menhir := KitLibrary.mesh("marsh_menhir", 0)
	assert_object(_rock(crag)).is_same(_rock(menhir))


func test_built_stone_keeps_the_atlas() -> void:
	assert_object(_rock(KitLibrary.mesh("wall_low_straight", 0))).is_null()


func test_copies_of_a_rock_do_not_ask_for_the_atlas_of_a_land() -> void:
	var rock := _rock(KitLibrary.mesh("marsh_crag", 0))
	var kept := KitSurface._copies.size()
	KitSurface.inked(rock, ShaderMaterial.new())
	KitSurface.tinted(rock, Color.GRAY)
	KitSurface.copy_of(rock)
	assert_int(KitSurface._copies.size()).is_equal(kept)


func _rock(mesh: Mesh) -> ShaderMaterial:
	for i in mesh.get_surface_count():
		var paint := mesh.surface_get_material(i) as ShaderMaterial
		if paint != null and paint.shader == LandDressing.STONE_SHADER:
			return paint
	return null
