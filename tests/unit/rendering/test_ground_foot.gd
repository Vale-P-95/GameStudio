extends GdUnitTestSuite
## The ground heaped at the foot of walls and props (GroundFoot, ground_foot.gdshaderinc).

const SHADERS := "res://assets/art/shaders/%s.gdshader"
const LANDS := ["floe", "narrows", "scrivenhold"]


func test_field_keeps_the_heights_of_the_land_and_no_mipmaps() -> void:
	var heights := Image.create_empty(4, 4, true, Image.FORMAT_RH)
	heights.fill(Color(41.5, 0.0, 0.0))

	var field := GroundFoot.field_of(heights)

	assert_int(field.get_format()).is_equal(Image.FORMAT_RF)
	assert_bool(field.has_mipmaps()).is_false()
	assert_float(field.get_pixel(2, 1).r).is_equal_approx(41.5, 0.001)


func test_land_value_carries_the_look_and_stays_in_range() -> void:
	var land := GroundFoot.land_of(512.0, {"climb": 0.4, "hide": 1.7, "round": -1.0})

	assert_vector(land).is_equal_approx(Vector4(512.0, 0.4, 1.0, 0.0), Vector4.ONE * 0.001)


func test_missing_values_take_the_defaults() -> void:
	var land := GroundFoot.land_of(256.0, {"climb": 0.2})

	assert_float(land.z).is_equal_approx(float(GroundFoot.DEFAULTS["hide"]), 0.001)


func test_a_land_without_the_block_leaves_the_surfaces_alone() -> void:
	GroundFoot.lay(Image.create_empty(2, 2, false, Image.FORMAT_RF), 2.0, {})

	assert_object(GroundFoot._field).is_null()


func test_the_three_lands_have_their_own_foot() -> void:
	for land: String in LANDS:
		var path := "res://src/levels/%s/data/%s_dressing.json" % [land, land]
		var rules: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
		assert_dict(rules["foot"]).contains_keys(["climb", "hide", "round", "color", "seam"])


func test_every_surface_of_the_kit_reads_it() -> void:
	for shader: String in ["kit_surface", "limestone", "floe_ice", "floe_rock", "floe_grain"]:
		var code := FileAccess.get_file_as_string(SHADERS % shader)
		assert_str(code).contains("ground_foot.gdshaderinc")
		assert_str(code).contains("foot_touch(")
