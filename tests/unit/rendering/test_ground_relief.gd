## The parts of the ground relief that need no graphics card.
extends GdUnitTestSuite

## The lines of the finished terrain shader that the relief hangs on, in their order.
const TERRAIN := """float light_of;
void vertex() {
	v_vertex = VERTEX;
	// Convert model space to view space w/ skip_vertex_transform
	VERTEX = v_vertex;
}

////////////////////////
// Fragment
////////////////////////
float random(in vec2 xy) {
	return fract(sin(dot(xy, vec2(12.9898, 78.233))) * 43758.5453);
}
void fragment() {
	vec2 uv = UV;
	// Lookup offsets, ID and blend weight
	plugin_blend();
	// normalize accumulated values back to 0.0 - 1.0 range.
	ALBEDO *= mix(vec3(1.0), detail, detail_strength * detail_near);
	ROUGHNESS = roughness;
}
void light() {
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION;
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
"""


func _layers() -> GroundReliefLayers:
	var layers := GroundReliefLayers.new()
	layers.depth = PackedFloat32Array([0.05, 0.04])
	layers.level = PackedFloat32Array([0.5, 0.25])
	layers.swell = PackedFloat32Array([1.0, 0.0])
	layers.joints = PackedFloat32Array([0.0, 1.0])
	return layers


func test_the_ring_shader_takes_our_pieces_and_drops_the_blend_of_the_plugin() -> void:
	var code := GroundRelief.ring_code(TERRAIN)
	assert_str(code).contains("Soil relief_soil(")
	assert_str(code).contains("relief_paint(top, base_ddx, base_ddy, mat);")
	assert_str(code).contains("min(ATTENUATION, v_sun)")
	assert_str(code).not_contains("plugin_blend();")
	assert_int(code.count("void vertex() {")).is_equal(1)
	assert_int(code.count("void fragment() {")).is_equal(1)


func test_an_unknown_terrain_shader_gives_no_relief() -> void:
	assert_str(GroundRelief.ring_code("")).is_empty()
	for line: String in ["// Lookup offsets, ID and blend weight", "	ROUGHNESS = roughness;"]:
		assert_str(GroundRelief.ring_code(TERRAIN.replace(line, ""))).is_empty()


func test_the_open_terrain_keeps_its_ground_in_the_shadow_pass() -> void:
	var code := GroundRelief.open_code(TERRAIN)
	assert_str(code).contains("uniform vec4 relief_box;")
	assert_str(code).contains("if (IN_SHADOW_PASS) {\n			v_vertex.y -= 0.40;")


func test_ring_and_terrain_turn_the_tiles_with_the_same_chance() -> void:
	for code: String in [GroundRelief.ring_code(TERRAIN), GroundRelief.open_code(TERRAIN)]:
		assert_str(code).contains("1597334677u")
		assert_str(code).not_contains("43758.5453")


func test_the_chance_of_a_cell_is_even_and_works_below_zero() -> void:
	var sum := 0.0
	for x in range(-16, 16):
		for y in range(-16, 16):
			var value := GroundRelief.chance(Vector2(x, y))
			assert_bool(value >= 0.0 and value < 1.0).is_true()
			sum += value
	assert_float(sum / 1024.0).is_equal_approx(0.5, 0.04)


func test_the_border_falls_on_whole_metres_and_moves_in_steps() -> void:
	var box := GroundRelief.border(Vector2(10.3, -7.6))
	assert_vector(box).is_equal(Vector4(-14.0, -32.0, 34.0, 16.0))
	assert_vector(GroundRelief.border(Vector2(10.9, -7.1))).is_equal(box)
	assert_vector(GroundRelief.border(Vector2(11.0, -7.1))).is_not_equal(box)


func test_the_table_fills_every_slot_of_the_terrain() -> void:
	var table := _layers().table()
	assert_int(table.size()).is_equal(32)
	assert_vector(table[1]).is_equal_approx(Vector4(0.04, 0.25, 0.0, 1.0), Vector4.ONE * 1e-6)
	assert_vector(table[2]).is_equal(Vector4.ZERO)


func test_the_height_is_smooth_and_goes_round_the_tile() -> void:
	var layers := _layers()
	var probes := Image.create(2, 4, false, Image.FORMAT_L8)
	probes.set_pixel(0, 2, Color.WHITE)
	probes.set_pixel(0, 3, Color.WHITE)
	layers.probes = probes
	assert_float(layers.height(0, Vector2(0.25, 0.25))).is_equal(0.0)
	assert_float(layers.height(1, Vector2(0.25, 0.25))).is_equal(1.0)
	assert_float(layers.height(1, Vector2(0.5, 0.25))).is_equal_approx(0.5, 1e-5)
	assert_float(layers.height(1, Vector2(-0.75, 5.25))).is_equal(1.0)


func test_without_probes_the_height_is_the_one_at_rest() -> void:
	assert_float(_layers().height(1, Vector2.ZERO)).is_equal(0.25)


func test_each_place_of_the_hole_leaves_out_the_cells_of_the_finer_grid() -> void:
	var half := GroundRelief.HALF
	for place: Vector2i in [Vector2i.ZERO, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.ONE]:
		var cells := 0
		var hole := Rect2(place - Vector2i.ONE * half / 2, Vector2i.ONE * half)
		for quarter in 4:
			var from := Vector2i(-half * (quarter & 1), -half * (quarter >> 1))
			var arrays := GroundRelief._piece_mesh(1, from, place).surface_get_arrays(0)
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			cells += arrays[Mesh.ARRAY_INDEX].size() / 6
			for point in points:
				assert_bool(hole.grow(-0.5).has_point(Vector2(point.x, point.z))).is_false()
		assert_int(cells).is_equal(4 * half * half - half * half)


func test_a_terrain_that_cannot_open_gives_no_relief() -> void:
	assert_str(GroundRelief.open_code("void vertex() {}")).is_empty()


func test_the_mipmap_bias_follows_the_viewport_that_draws() -> void:
	var small: SubViewport = auto_free(SubViewport.new())
	assert_float(GroundRelief.mip_bias(small)).is_equal(0.0)
	small.texture_mipmap_bias = -1.0
	small.scaling_3d_scale = 0.5
	small.use_taa = true
	assert_float(GroundRelief.mip_bias(small)).is_equal_approx(-2.5, 1e-5)
