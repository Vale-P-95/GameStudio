extends GdUnitTestSuite
## The barks of tools/art/bark: every model on the list exists and finds its pictures.

const DIR := "res://assets/art/3d/environments/trees/"


func _barks() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(DIR + "textures/bark/barks.json"))


func test_every_listed_model_exists_and_has_its_bark() -> void:
	var models: Dictionary = _barks()["models"]
	assert_int(models.size()).is_greater(0)
	for model: String in models:
		assert_bool(ResourceLoader.exists("%s%s_LOD0.glb" % [DIR, model])).is_true()
		var base := "%stextures/bark/tree_bark_%s" % [DIR, models[model]]
		assert_bool(ResourceLoader.exists(base + "_albedo.webp")).is_true()
		assert_bool(ResourceLoader.exists(base + "_normal.webp")).is_true()
		assert_str(TreeLibrary.bark_of(model)).is_equal(models[model])


func test_looks_only_name_uniforms_of_the_shader() -> void:
	var known := {}
	for entry: Dictionary in TreeLibrary.BARK_SHADER.get_shader_uniform_list():
		known[entry["name"]] = true
	var looks: Dictionary = _barks()["looks"]
	for bark: String in looks:
		for value: String in looks[bark]:
			assert_bool(known.has(value)).override_failure_message(value).is_true()


func test_a_new_bark_wears_its_own_pictures_and_moss() -> void:
	var paint := TreeLibrary.bark_material("oak_plains")
	var picture: Texture2D = paint.get_shader_parameter("bark_tex")
	assert_str(picture.resource_path).contains("tree_bark_oak_plains")
	assert_object(paint.get_shader_parameter("moss_tex")).is_not_null()


func test_a_tree_off_the_list_keeps_the_bark_of_its_atlas() -> void:
	assert_str(TreeLibrary.bark_of("tree_persimmon_a")).is_empty()


func test_a_land_gives_its_own_bark_to_a_shared_tree() -> void:
	assert_str(TreeLibrary.bark_of("tree_cedar_a", "narrows")).is_equal("cedar_salt")
	assert_str(TreeLibrary.bark_of("tree_cedar_a", "eight_vales")).is_equal("cedar_vales")
	assert_str(TreeLibrary.bark_of("tree_cedar_a")).is_equal("cedar_column")
	var here := TreeLibrary.mesh("tree_cedar_a", "cedar@narrows")
	var there := TreeLibrary.mesh("tree_cedar_a", "cedar")
	assert_object(here.surface_get_material(0)).is_not_same(there.surface_get_material(0))
	assert_object(here.surface_get_material(1)).is_same(there.surface_get_material(1))


func test_the_wood_of_the_kits_wears_the_bark_of_its_land() -> void:
	var barks := {
		"mountain_cliff_pine": "pine_vales",
		"coast_brim_pine": "pine_coast",
		"floe_dead_tree": "driftwood",
		"floe_bell_tree": "driftwood",
		"floe_birch_gold": "birch_ice",
		"floe_willow_red": "driftwood",
		"mountain_blossom_tree": "cherry_vales",
		"mountain_cherry_a": "cherry_vales",
		"mountain_cherry_b": "cherry_vales",
		"mountain_mulberry": "ginkgo_vales",
		"mountain_mulberry_tree": "ginkgo_vales",
		"mountain_orchard_tree": "maple_gorge",
		"mountain_ruin_wall_tree": "thorn_plains",
		"mountain_wishing_tree": "maple_bent",
		"hold_arch_garden_tree": "linden_city",
		"marsh_wish_willow": "willow_marsh",
		"dead_tree": "oak_dry",
		"forest_root_pool": "cedar_giant",
		"castle_keep": "thorn_plains",
		"fallen_trunk": "oak_dry",
		"old_stump": "oak_plains",
		"root_tangle": "oak_dry",
		"mountain_stump_sapling": "maple_gorge",
		"mountain_stump_fern": "cedar_vales",
		"mountain_log_roots": "pine_vales",
		"coast_driftlog": "cedar_salt",
		"coast_driftroot": "cedar_salt",
		"coast_stump": "pine_coast",
		"floe_driftwood": "driftwood",
		"floe_stump_a": "pine_frost",
		"floe_stump_b": "driftwood",
		"floe_fungus_log": "pine_frost",
		"floe_krummholz_a": "pine_frost",
		"floe_krummholz_b": "pine_frost",
		"hold_topiary_a": "linden_city",
		"hold_topiary_b": "linden_city",
	}
	for piece: String in barks:
		var worn := TreeLibrary.bark_material(barks[piece])
		for level in KitLibrary.LOD_SUFFIXES.size():
			var tree := KitLibrary.mesh(piece, level)
			var found := range(tree.get_surface_count()).any(
				func(i: int) -> bool: return tree.surface_get_material(i) == worn
			)
			assert_bool(found).override_failure_message("%s %d" % [piece, level]).is_true()
