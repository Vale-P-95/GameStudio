extends GdUnitTestSuite
## Lossless textures of the 3D world are switched to compressed, everything else stays.

const FILE := "user://vram_textures_test.png.import"


func _write(importer: String, mode: int) -> void:
	var config := ConfigFile.new()
	config.set_value("remap", "importer", importer)
	config.set_value("params", "compress/mode", mode)
	config.save(FILE)


func after_test() -> void:
	DirAccess.remove_absolute(FILE)


func test_a_lossless_texture_becomes_compressed_once() -> void:
	_write("texture", 0)

	assert_bool(VramTextures.fix(FILE)).is_true()
	assert_bool(VramTextures.fix(FILE)).is_false()


func test_models_and_chosen_settings_are_left_alone() -> void:
	_write("scene", 0)
	assert_bool(VramTextures.fix(FILE)).is_false()
	_write("texture", 1)
	assert_bool(VramTextures.fix(FILE)).is_false()
