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
	for path in ["piante_rupe", "piante_scogliera", "fiori_porto", "rocce_rupe", "alberi_porto"]:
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


## They are laid by the hundred: far away each one has to cost little more than a tuft of grass.
func test_the_plants_of_the_cliff_are_light_from_afar() -> void:
	var far := "_l%d" % (ShorePlants.LEVELS - 1)
	for list: String in ["piante_scogliera", "fiori_porto"]:
		var path := "res://assets/art/environments/narrows_riva/%s.glb" % list
		var built: Node = auto_free((load(path) as PackedScene).instantiate())
		for found: MeshInstance3D in built.find_children("*" + far, "MeshInstance3D", true, false):
			@warning_ignore("integer_division")
			var triangles := found.mesh.get_faces().size() / 3
			assert_int(triangles).override_failure_message(String(found.name)).is_less(320)


## Five flowers on one material and one sheet: more kinds must not mean more things to draw apart.
func test_the_five_flowers_share_the_leaves_of_the_others() -> void:
	var names := _library_names("res://assets/art/environments/narrows_riva/fiori_porto.glb")
	for plant: String in ["silene", "vulneraria", "camomilla", "jasione", "ombelico"]:
		for shape: String in ["a", "b"]:
			assert_array(names).contains(["%s_%s_l0" % [plant, shape]])
	var path := "res://assets/art/environments/narrows_riva/fiori_porto.glb"
	# Read anew: the harbour, if a test before this one has opened it, dresses the meshes it shares.
	var fresh := ResourceLoader.load(path, "PackedScene", ResourceLoader.CACHE_MODE_IGNORE)
	var built: Node = auto_free((fresh as PackedScene).instantiate())
	for found: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		assert_int(found.mesh.get_surface_count()).is_equal(1)
		assert_str(found.mesh.surface_get_material(0).resource_name).is_equal("foglie_rupe")


func test_the_harbour_has_more_than_grass_heather_and_gorse() -> void:
	var grown := {}
	var lists: Array[String] = ["scogliera_terra", "scogliera_fughe", "fiori_terra", "fiori_fughe"]
	for list in lists:
		var path := "res://src/levels/narrows_porto/riva/%s.tres" % list
		for kind in (load(path) as ShorePlanting).kinds:
			var plant := kind.get_slice("_", 0)
			grown[plant] = grown.get(plant, 0) + 1
	var plants := ["armeria", "finocchio", "felce", "muschio"]
	plants.append_array(["silene", "vulneraria", "camomilla", "jasione", "ombelico"])
	for plant: String in plants:
		assert_int(grown.get(plant, 0)).override_failure_message(plant).is_greater(50)


func test_no_gap_between_levels() -> void:
	var until: PackedFloat32Array = [6.0, 18.0, 70.0]
	for level in ShorePlants.LEVELS - 1:
		var near := TideCorner.level_range(level, until)
		var far := TideCorner.level_range(level + 1, until)
		assert_float(near.y).is_greater(far.x)


func test_low_plants_pass_from_a_level_to_the_next_without_a_hole() -> void:
	var plants := ShorePlants.new()
	plants.library = load(LIBRARY)
	plants.planting = load(PLANTING)
	add_child(auto_free(plants))
	var before: MeshInstance3D = null
	var passed := 0
	for drawn: MeshInstance3D in plants.find_children("*", "MeshInstance3D", false, false):
		if (
			not drawn.has_meta(ShorePlants.ENDS)
			or drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		):
			continue
		var worn := drawn.get_surface_override_material(0) as ShaderMaterial
		var comes: Vector2 = worn.get_shader_parameter(&"arriva")
		if comes.y > 0.0:
			# The same dots, on the same metres, and both drawn all along.
			var left := before.get_surface_override_material(0) as ShaderMaterial
			assert_vector(left.get_shader_parameter(&"parte")).is_equal(comes)
			# The engine and the leaves measure from the same point: none is drawn for nothing.
			assert_vector(drawn.custom_aabb.get_center()).is_equal_approx(
				Vector3.ZERO, Vector3.ONE * 0.001
			)
			assert_bool(drawn.custom_aabb.grow(0.001).encloses(drawn.mesh.get_aabb())).is_true()
			assert_float(before.visibility_range_end).is_equal_approx(comes.y, 0.001)
			assert_float(drawn.visibility_range_begin).is_less(comes.x + 0.001)
			passed += 1
		before = drawn
	assert_int(passed).is_greater(0)
	assert_int(ShorePlants.banded().size()).is_less(40)


## The sun draws them several times: fewer metres in which two are drawn, but never at once.
func test_what_only_throws_a_shadow_changes_in_fewer_metres() -> void:
	var plants := ShorePlants.new()
	plants.library = load(LIBRARY)
	plants.planting = load(PLANTING)
	plants.light_above = 1
	add_child(auto_free(plants))
	var found := 0
	for shade: MeshInstance3D in plants.find_children("*", "MeshInstance3D", false, false):
		if (
			not shade.has_meta(ShorePlants.ENDS)
			or shade.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		):
			continue
		var worn := shade.get_surface_override_material(0) as ShaderMaterial
		var goes: Vector2 = worn.get_shader_parameter(&"parte")
		assert_float(goes.y - goes.x).is_equal_approx(ShorePlants.SHADE_BAND, 0.001)
		assert_float(shade.visibility_range_end).is_equal_approx(goes.y, 0.001)
		found += 1
	assert_int(found).is_greater(0)
	# There are tens of thousands of them: nobody follows them one by one.
	for switch in LevelBlend.switches_of(plants.get_children()):
		for node in switch.near + switch.far:
			assert_bool(node.has_meta(ShorePlants.ENDS)).is_false()


func test_two_levels_are_drawn_together_for_as_few_metres_far_away_as_near() -> void:
	for distance: float in [5.0, 8.0, 26.0]:
		var band := ShorePlants.band_at(distance)
		assert_float(band.y - band.x).is_equal_approx(ShorePlants.BAND, 0.001)
	# Alone, with nothing drawn twice, a plant may take longer to vanish.
	var last := ShorePlants.band_at(140.0, true)
	assert_float(last.y - last.x).is_equal_approx(ShorePlants.VANISH_AT_MOST, 0.001)


func test_trial_trees_have_mesh_and_material_at_every_level() -> void:
	var names := _library_names("res://assets/art/environments/narrows_riva/alberi_porto.glb")
	var planting := (
		load("res://src/levels/narrows_porto/riva/harbour_trial_trees.tres") as ShorePlanting
	)
	assert_int(planting.places.size()).is_equal(planting.kinds.size())
	for kind in planting.kinds:
		for level in ShorePlants.LEVELS:
			assert_array(names).contains(["%s_l%d" % [kind, level]])
	for worn: String in [
		"chioma_porto",
		"chioma_porto_l",
		"chioma_gomena",
		"chioma_gomena_l",
		"corteccia_leccio",
		"corteccia_corbezzolo",
		"corteccia_gomena",
	]:
		assert_object(load(TideCorner.MATERIALS % worn)).is_instanceof(Material)


func test_trial_trees_stand_on_ground_all_around() -> void:
	var riva := "res://src/levels/narrows_porto/riva/"
	var planting := load(riva + "harbour_trial_trees.tres") as ShorePlanting
	var feet := load(riva + "harbour_trial_feet.tres") as TreeFeet
	var points := feet.side * feet.side
	assert_int(feet.ground.size()).is_equal(planting.places.size())
	for i in planting.places.size():
		assert_int(feet.ground[i].size()).is_equal(points)
		assert_int(feet.earth[i].size()).is_equal(points)
		assert_int(feet.tint[i].size()).is_equal(points)
		# The foot stands on the meadow, and at the rim the earth has gone under it.
		assert_float(feet.height(feet.ground[i], Vector2.ZERO)).is_between(0.0, 0.15)
		var rim := Vector2(feet.half, 0.0)
		assert_float(feet.height(feet.earth[i], rim)).is_less(feet.height(feet.ground[i], rim))


func test_height_of_a_foot_is_read_between_the_points() -> void:
	var feet := TreeFeet.new()
	feet.half = 1.0
	feet.side = 2
	var slope := PackedFloat32Array([0.0, 1.0, 0.0, 1.0])
	assert_float(feet.height(slope, Vector2.ZERO)).is_equal_approx(0.5, 0.001)
	assert_float(feet.height(slope, Vector2(5.0, 0.0))).is_equal_approx(1.0, 0.001)


func test_the_far_leaves_told_to_the_tools_are_those_that_are_worn() -> void:
	var plants := ShorePlants.new()
	plants.library = load(LIBRARY)
	plants.planting = load(PLANTING)
	add_child(auto_free(plants))
	var told := ShorePlants.still_leaves()
	var worn := 0
	for drawn: MeshInstance3D in plants.find_children("*", "MeshInstance3D", false, false):
		if drawn.has_meta(ShorePlants.ENDS):
			var paint := drawn.get_surface_override_material(0) as ShaderMaterial
			if paint.shader == ShorePlants.STILL_FLAT_LEAVES:
				assert_array(told).contains([paint])
				worn += 1
	assert_int(worn).is_greater(0)


## The relief of a leaf is smaller than a dot of the screen from the second level on.
func test_leaves_lose_their_relief_from_the_second_level_and_the_wind_at_the_last() -> void:
	var near := load(TideCorner.MATERIALS % "foglie_rupe") as ShaderMaterial
	var flat := ShorePlants.flat_of(near) as ShaderMaterial
	var far := ShorePlants.still_of(flat) as ShaderMaterial
	assert_object(near.shader).is_same(ShorePlants.LEAVES)
	assert_object(flat.shader).is_same(ShorePlants.FLAT_LEAVES)
	assert_object(far.shader).is_same(ShorePlants.STILL_FLAT_LEAVES)
	assert_object(far.get_shader_parameter(&"colore")).is_same(near.get_shader_parameter(&"colore"))
	assert_object(ShorePlants.flat_of(near)).is_same(flat)
	assert_array(ShorePlants.still_leaves()).contains([far])


func test_needles_and_stone_keep_their_relief() -> void:
	for worn: String in ["foglie_alte", "corteccia"]:
		var material := load(TideCorner.MATERIALS % worn) as Material
		assert_object(ShorePlants.flat_of(material)).is_same(material)


## The leaves put the push of the wind on corners that are in the world already.
func test_every_shader_of_leaves_works_in_the_world() -> void:
	var folder := "res://assets/art/environments/narrows_riva/"
	var found := 0
	for file in DirAccess.get_files_at(folder):
		if file.get_extension() != "gdshader":
			continue
		var code := (load(folder + file) as Shader).code
		if code.contains("foglie_porto.gdshaderinc") or code.contains("chiome_alberi.gdshaderinc"):
			found += 1
			assert_str(code).override_failure_message(file).contains("world_vertex_coords")
	assert_int(found).is_equal(11)


## FSR 2 has the engine read every picture finer already; without it the leaves ask for it.
func test_leaves_are_read_less_finely_only_under_fsr2() -> void:
	assert_float(ShorePlants.sharpness_for(Viewport.SCALING_3D_MODE_FSR2)).is_equal(0.0)
	assert_float(ShorePlants.sharpness_for(Viewport.SCALING_3D_MODE_BILINEAR)).is_equal(1.0)
