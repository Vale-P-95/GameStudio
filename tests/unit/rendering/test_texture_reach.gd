extends GdUnitTestSuite
## Far models keep small copies of their textures (TextureReach): the copies must never be coarser
## than what the camera reads, and must be read from the right place of the file.

const FILE := "user://test_texture_levels.ctex"
const SCREEN := 1440.0


func after_test() -> void:
	if FileAccess.file_exists(FILE):
		DirAccess.remove_absolute(FILE)


## A texture file as Godot writes it, 16x16 in blocks of 16 bytes: the bytes of each level hold
## the number of the level.
func _write_file(declared := 16) -> void:
	var file := FileAccess.open(FILE, FileAccess.WRITE)
	file.store_buffer("GST2".to_ascii_buffer())
	for value: int in [1, declared, declared, 0, 0, 0, 0, 0, 0]:
		file.store_32(value)
	file.store_16(16)
	file.store_16(16)
	file.store_32(4)
	file.store_32(Image.FORMAT_BPTC_RGBA)
	for level in 5:
		var blocks := maxi(4 >> level, 1)
		var bytes := PackedByteArray()
		bytes.resize(blocks * blocks * 16)
		bytes.fill(level)
		file.store_buffer(bytes)
	file.close()


func test_a_level_is_read_from_its_place_in_the_file() -> void:
	_write_file()
	var levels := TextureLevels.open(FILE)
	assert_object(levels).is_not_null()
	assert_int(levels.count).is_equal(5)
	assert_int(levels.bytes_from(0)).is_equal((16 + 4 + 1 + 1 + 1) * 16)
	var half := levels.read(1)
	assert_int(half.get_width()).is_equal(8)
	assert_bool(half.has_mipmaps()).is_true()
	assert_int(half.get_data()[0]).is_equal(1)
	assert_int(half.get_data()[4 * 16]).is_equal(2)


func test_a_file_that_is_not_a_whole_chain_is_left_alone() -> void:
	_write_file(32)
	assert_object(TextureLevels.open(FILE)).is_null()
	assert_object(TextureLevels.open("user://not_there.ctex")).is_null()


func test_each_level_is_a_quarter_of_the_one_before() -> void:
	var offsets := TextureLevels.offsets_of(4096, 4096, 16, 13)
	assert_int(offsets[1]).is_equal(4096 * 4096)
	assert_int(offsets[2] - offsets[1]).is_equal(2048 * 2048)


func test_the_level_is_whole_near_and_one_more_at_twice_the_distance() -> void:
	var pixels := TextureLevels.pixels_per_metre(SCREEN, deg_to_rad(70.0), 16.0 / 9.0)
	assert_float(TextureLevels.level_at(pixels, 0.5, pixels)).is_equal(0.0)
	assert_float(TextureLevels.level_at(pixels, 2.0, pixels)).is_equal_approx(1.0, 0.001)
	assert_float(TextureLevels.level_at(pixels, 4.0, pixels)).is_equal_approx(2.0, 0.001)


func test_the_corner_of_the_screen_asks_for_more_than_its_middle() -> void:
	var middle := SCREEN / (2.0 * tan(deg_to_rad(35.0)))
	var corner := TextureLevels.pixels_per_metre(SCREEN, deg_to_rad(70.0), 16.0 / 9.0)
	assert_float(corner / middle).is_equal_approx(3.04, 0.01)


func test_a_stretched_picture_counts_along_its_sparse_side() -> void:
	# Four turns of the picture on a metre one way, half a turn the other way.
	var sparse := TextureLevels.sparse_side(
		Vector3(1, 0, 0), Vector3(0, 0, 1), Vector2(4, 0), Vector2(0, 0.5)
	)
	assert_float(sparse).is_equal_approx(0.5, 0.0001)
	# The same surface cut along the slant gives the same answer.
	sparse = TextureLevels.sparse_side(
		Vector3(1, 0, 1), Vector3(0, 0, 1), Vector2(4, 0.5), Vector2(0, 0.5)
	)
	assert_float(sparse).is_equal_approx(0.5, 0.0001)


func test_a_plane_knows_how_dense_it_is() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(4.0, 2.0)
	assert_float(TextureLevels.sparsest_uv(plane, 0)).is_equal_approx(0.25, 0.0001)


func test_a_material_says_how_it_repeats_its_pictures() -> void:
	var material := StandardMaterial3D.new()
	material.albedo_texture = GradientTexture2D.new()
	material.uv1_scale = Vector3(3.0, 2.0, 1.0)
	assert_float(TextureReach.slots_of(material)[0].scale).is_equal_approx(2.0, 0.0001)


func test_a_material_that_cannot_be_measured_keeps_its_pictures_whole() -> void:
	var material := StandardMaterial3D.new()
	material.albedo_texture = GradientTexture2D.new()
	material.detail_enabled = true
	assert_float(TextureReach.slots_of(material)[0].scale).is_equal(0.0)
	var custom := ShaderMaterial.new()
	custom.shader = Shader.new()
	custom.shader.code = "shader_type spatial; uniform sampler2D unknown_map;"
	custom.set_shader_parameter("unknown_map", GradientTexture2D.new())
	assert_float(TextureReach.slots_of(custom)[0].scale).is_equal(0.0)


## A shader changed later must not read its pictures in a way that READS does not know.
func test_the_shaders_still_read_their_pictures_as_listed() -> void:
	for shader_name: String in TextureReach.READS:
		var path := "res://assets/art/shaders/%s.gdshader" % shader_name
		var code := FileAccess.get_file_as_string(path)
		var part := path + "inc"
		for include: String in [part, part.replace("_thin", "")]:
			if FileAccess.file_exists(include):
				code += FileAccess.get_file_as_string(include)
		for uniform: String in TextureReach.READS[shader_name]:
			var calls := RegEx.create_from_string(
				"texture\\w*\\(\\s*%s\\s*,\\s*([\\w.]+)" % uniform
			)
			var found := calls.search_all(code)
			assert_array(found).override_failure_message(uniform).is_not_empty()
			for call in found:
				var known: Array[String] = ["UV", "uv", "p.zy", "p.xz", "p.xy"]
				assert_array(known).contains([call.get_string(1)])
	var part_code := FileAccess.get_file_as_string("res://assets/art/shaders/weapon_part.gdshader")
	assert_str(part_code).contains("vec2 uv = UV * tiles;")
	assert_str(part_code).contains("texture(detail_map, uv * vec2(0.37, 0.23) + 0.31)")
