## The parts of the ground memory that need no graphics card.
extends GdUnitTestSuite

const SPAN := 48.0
const TILE_METRES := SPAN / GroundMemory.TILES
const SHADER := """shader_type spatial;
uniform float _vertex_density = 1.0;
uniform highp sampler2DArray _height_maps : repeat_disable;
uniform sampler2D noise_texture : source_color;
uniform vec2 _region_locations[64];
varying vec3 v_vertex;
void vertex() {
	float dual_scale_far = 1.0;
}
float helper() { return 1.0; }
void fragment() {
	bool one_ground = false;
	if (bilerp) {}
	accumulate_material(base_ddx, base_ddy, TNB, one_ground ? 1.0 : 0.5);
	if (bilerp && !one_ground) {
	}
	float weight_inv = 1.0 / max(mat.total_weight, 1e-8);
	vec3 normal_map = fma(a, b, c);
}
"""


func test_the_window_is_centred_and_moves_by_whole_tiles() -> void:
	var still := GroundMemory.window_around(Vector2.ZERO, SPAN)
	assert_vector(still.get_center()).is_equal(Vector2i.ZERO)
	assert_int(still.size.x).is_equal(GroundMemory.TILES)
	var near := GroundMemory.window_around(Vector2(TILE_METRES * 0.4, 0.0), SPAN)
	assert_that(near).is_equal(still)
	var next := GroundMemory.window_around(Vector2(-TILE_METRES, 0.0), SPAN)
	assert_vector(next.position).is_equal(still.position + Vector2i.LEFT)


func test_only_the_inside_of_the_painted_square_can_be_read() -> void:
	var metres := GroundMemory.readable(GroundMemory.window_around(Vector2.ZERO, SPAN), SPAN)
	assert_float(metres.x).is_greater(-SPAN / 2.0)
	assert_float(metres.z).is_less(SPAN / 2.0)
	assert_float(metres.z).is_greater(SPAN / 2.0 - TILE_METRES)


func test_nothing_can_be_read_before_the_first_tiles() -> void:
	var metres := GroundMemory.readable(Rect2i(), SPAN)
	assert_float(metres.x).is_greater(metres.z)


func test_a_terrain_shader_that_changed_is_left_alone() -> void:
	assert_bool(GroundMemoryCode.fits(SHADER)).is_true()
	assert_bool(GroundMemoryCode.fits(SHADER.replace("one_ground", "other"))).is_false()


func test_the_painter_takes_over_the_values_and_the_functions_of_the_terrain() -> void:
	var lists: Array[String] = []
	var code := GroundMemoryCode.painter(SHADER, func(_name: String) -> Variant: return 0.5, lists)
	assert_array(lists).contains_exactly(["_region_locations"])
	assert_str(code).contains("const float _vertex_density = float(0.500000000);")
	assert_str(code).contains("layout(set = 0, binding = 0) uniform sampler2DArray _height_maps;")
	assert_str(code).contains("float helper()")
	assert_str(code).not_contains("void vertex()")
	assert_str(code).not_contains("noise_texture")


func test_the_reader_skips_the_blend_only_where_the_ground_is_kept() -> void:
	var layers: Array[Vector2i] = [Vector2i(0, 0), Vector2i(1, 2)]
	var code := GroundMemoryCode.reader(
		SHADER, PackedFloat32Array([48.0, 96.0]), layers, 96.0, 12.0
	)
	assert_str(code).contains("if (!kept) accumulate_material(")
	assert_str(code).contains("if (bilerp && !one_ground && !kept) {")
	assert_str(code).contains("{48.0000, 96.0000}")
	assert_str(code).contains("{ivec2(0, 0), ivec2(1, 2)}")


func test_the_colours_of_the_layers_arrive_linear_like_in_the_terrain() -> void:
	var bytes := GroundMemory.bytes_of(PackedColorArray([Color(0.5, 1.0, 0.0)]))
	assert_float(bytes.decode_float(0)).is_equal_approx(0.2140, 0.001)
	assert_float(bytes.decode_float(4)).is_equal_approx(1.0, 0.001)
