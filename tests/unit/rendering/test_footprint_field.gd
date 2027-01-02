## Footprints on snow and mud: where the prints are kept, what is drawn again and what the shaders
## are given.
extends GdUnitTestSuite

const GROUND := 'shader_type spatial;\n#include "%s"\nvoid fragment() {\n%s}\n'
const INCLUDE := "res://src/rendering/footprint_ground.gdshaderinc"
const CALL := """	float rough = 1.0;
	footprints_on(VERTEX, CAMERA_POSITION_WORLD, VIEW_MATRIX, ALBEDO, NORMAL, rough);
	ROUGHNESS = rough;
"""


func _field() -> FootprintField:
	return auto_free(FootprintField.new())


func _boot(field: FootprintField, at: Vector3, lasting := -1.0) -> void:
	var size := Vector2(0.15, 0.33)
	field.stamp(
		at,
		Vector3.FORWARD,
		FootprintField.Kind.BOOT,
		size,
		0.1,
		FootprintField.Surface.SNOW,
		false,
		lasting
	)


func test_the_include_compiles_in_a_ground_and_asks_for_the_map() -> void:
	var shader := Shader.new()
	shader.code = GROUND % [INCLUDE, CALL]
	var names := shader.get_shader_uniform_list().map(
		func(entry: Dictionary) -> String: return entry["name"]
	)
	assert_array(names).contains(["footprint_map", "footprint_window", "footprint_sun"])


func test_a_dressed_material_receives_the_map() -> void:
	var paint := ShaderMaterial.new()
	paint.shader = Shader.new()
	paint.shader.code = GROUND % [INCLUDE, CALL]
	_field().dress(paint)
	assert_object(paint.get_shader_parameter("footprint_map")).is_instanceof(Texture2DRD)


func test_the_compute_shader_compiles() -> void:
	assert_str(FootprintField.SHADER.get_spirv().compile_error_compute).is_empty()


func test_a_print_has_the_length_the_shader_reads() -> void:
	var one := FootprintField.Print.new()
	one.at = Vector2(3.0, -2.0)
	one.life = 9.0
	var bytes := FootprintField.packed(one, Vector2.UP, Vector2(0.2, 0.3), 0.1, 1, 1, true)
	assert_int(bytes.size()).is_equal(FootprintField.FLOATS * 4)
	assert_float(bytes.decode_float(4)).is_equal(-2.0)
	assert_float(bytes.decode_float(28)).is_equal(9.0)
	assert_float(bytes.decode_float(36)).is_equal(-2.0)  # left paw
	assert_float(bytes.decode_float(40)).is_equal(1.0)


func test_a_print_across_an_edge_is_kept_by_both_squares() -> void:
	var cells := FootprintField.cells_around(Vector2(2.5, 1.0), 0.2, 2.56)
	assert_array(cells).contains_exactly([Vector2i(0, 0), Vector2i(1, 0)])


func test_the_map_wraps_around_before_zero_too() -> void:
	assert_that(FootprintField.slot_of(Vector2i(-1, 9), 8)).is_equal(Vector2i(7, 1))


func test_the_texels_drawn_hold_the_print_and_can_be_halved() -> void:
	var place := FootprintField.texels_around(Vector2(-1.03, 2.01), 0.3, 0.02)
	assert_int(posmod(place.position.x, 4)).is_equal(0)
	assert_int(place.size.x % 4).is_equal(0)
	assert_float(place.position.x * 0.02).is_less_equal(-1.33)
	assert_float(place.end.x * 0.02).is_greater_equal(-0.73)


func test_a_square_never_holds_more_prints_than_it_can_draw() -> void:
	var field := _field()
	for i in FootprintField.MOST_IN_A_TILE + 20:
		_boot(field, Vector3(1.2, 0.0, 1.2))
	assert_int(field.count_near(Vector3(1.0, 0.0, 1.0))).is_equal(FootprintField.MOST_IN_A_TILE)


func test_the_land_forgets_the_oldest_prints_but_not_the_track_of_a_quest() -> void:
	var field := _field()
	field.most_prints = 64
	_boot(field, Vector3(1.2, 0.0, 1.2), 0.0)
	_boot(field, Vector3(1.4, 0.0, 1.2))
	for i in 80:
		_boot(field, Vector3(50.0 + i * 3.0, 0.0, 1.2))
	assert_int(field.count_near(Vector3(1.0, 0.0, 1.0))).is_equal(1)
	assert_int(field.count_near(Vector3(50.0 + 79 * 3.0, 0.0, 1.2))).is_equal(1)


func test_a_walker_leaves_left_and_right_prints_only_on_soft_ground() -> void:
	var field := _field()
	var body: Node3D = auto_free(Node3D.new())
	add_child(body)
	var gait := {"kind": 0, "size": Vector2(0.15, 0.33), "stride": 0.5, "side": 0.1, "depth": 0.1}
	field.follow(body, gait, func(at: Vector3) -> int: return 0 if at.z < 2.0 else -1)
	for i in 40:
		body.global_position.z += 0.1
		field._walk()
	assert_int(field.count_near(Vector3(0.1, 0.0, 0.5))).is_between(3, 4)
	assert_int(field.count_near(Vector3(0.1, 0.0, 3.5))).is_equal(0)


func test_the_map_costs_what_we_say() -> void:
	assert_int(FootprintField.bytes_of_map(1024)).is_equal(5505024)


func test_old_prints_are_drawn_again_less_often() -> void:
	assert_float(FootprintField.patience(0.0)).is_equal_approx(0.1, 0.001)
	assert_float(FootprintField.patience(100.0)).is_greater(FootprintField.patience(10.0))


func test_a_print_of_sand_knows_when_the_foot_left_and_when_the_water_came() -> void:
	var field := _field()
	var one := field.stamp(
		Vector3.ONE,
		Vector3.FORWARD,
		FootprintField.Kind.BOOT,
		Vector2(0.11, 0.28),
		0.05,
		FootprintField.Surface.SAND
	)
	assert_float(one.bytes.decode_float(FootprintField.LIFTED_AT)).is_equal(FootprintField.NOT_YET)
	assert_bool(FootprintField.is_washed(one)).is_false()

	field.lift(one, 0.5)
	assert_float(one.bytes.decode_float(FootprintField.LIFTED_AT)).is_equal(0.0)
	assert_float(one.bytes.decode_float(FootprintField.PUSHED_AT)).is_equal(0.5)
	assert_float(one.moves_until).is_equal(FootprintField.SLIDES)

	field.wash(one)
	assert_bool(FootprintField.is_washed(one)).is_true()
	assert_float(one.life).is_equal_approx(FootprintField.WASHES, 0.001)


func test_only_the_squares_with_a_print_are_marked() -> void:
	var window := Rect2i(Vector2i(-3, 5), Vector2i(8, 8))
	assert_vector(FootprintField.bits_of([], window)).is_equal(Vector2i.ZERO)
	# The square -1, 8 wraps to column 7 of row 0; 0, 12 to row 4; 40, 40 is out of the window.
	var bits := FootprintField.bits_of([Vector2i(-1, 8), Vector2i(0, 12), Vector2i(40, 40)], window)
	assert_vector(bits).is_equal(Vector2i(1 << 7, 1))
