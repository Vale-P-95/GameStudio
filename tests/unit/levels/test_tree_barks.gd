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
