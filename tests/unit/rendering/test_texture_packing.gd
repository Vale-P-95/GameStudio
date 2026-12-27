extends GdUnitTestSuite
## The step that compresses the pictures of the models (E-134) must know the settings Godot
## writes for them.

const Pack := preload("res://tools/godot/memory_lens/pack_textures.gd")
const WRITTEN := """[params]

compress/mode=0
compress/high_quality=false
compress/normal_map=0
"""


func test_turns_an_uncompressed_picture_into_bc7() -> void:
	var packed := Pack.turned(WRITTEN, Pack.PLAIN, Pack.PACKED)
	assert_str(packed).contains("compress/mode=2")
	assert_str(packed).contains("compress/high_quality=true")


func test_leaves_an_already_packed_picture_alone() -> void:
	var packed := Pack.turned(WRITTEN, Pack.PLAIN, Pack.PACKED)
	assert_str(Pack.turned(packed, Pack.PLAIN, Pack.PACKED)).is_equal(packed)


func test_takes_a_model_picture_without_the_mark_of_godot() -> void:
	var folder := "res://assets/art/3d/"
	assert_bool(Pack._belongs(folder + "weapons/hero/bow_T_Bow_N.webp.import", WRITTEN)).is_true()
	assert_bool(Pack._belongs("res://assets/ui/kit/seal.png.import", WRITTEN)).is_false()


func test_leaves_masks_concepts_and_data_maps() -> void:
	for path: String in [
		"res://assets/art/3d/characters/wren/wear/T_Wren_WearMask_floe.png.import",
		"res://assets/art/concept/creatures/hodag/hodag.png.import",
		"res://assets/art/shaders/wren_socket_gain.png.import",
	]:
		assert_bool(Pack._belongs(path, WRITTEN)).override_failure_message(path).is_false()


func test_gives_the_smaller_levels_to_masks_too() -> void:
	var mask := "res://assets/art/3d/characters/wren/wear/T_Wren_WearMask_floe.png.import"
	assert_bool(Pack._on_model(mask, WRITTEN)).is_true()
	var flat := "[params]\n\nmipmaps/generate=false\n"
	assert_str(Pack.turned(flat, Pack.NO_LEVELS, Pack.LEVELS)).contains("mipmaps/generate=true")
