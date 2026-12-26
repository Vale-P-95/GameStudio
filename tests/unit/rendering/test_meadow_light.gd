extends GdUnitTestSuite
## Light inside the meadow (LightInMatter): off, the grass is the one of always; on, the formulas of
## meadow_light.gdshaderinc hand back no more light than comes in, and the blades, the map and the
## ground agree on where the grass stands.

const LIGHT := "res://assets/art/shaders/meadow_light.gdshaderinc"
const RINGS: Array[Dictionary] = [
	{"litter": true, "cell": 5, "reach": 1, "per_cell": 9, "scale": [1, 1], "kinds": ["twigs"]},
	{
		"seed": 3,
		"cell": 5,
		"reach": 1,
		"per_cell": 54,
		"scale": [0.8, 1.2],
		"kinds": ["dry", "moss", "tall"],
		"fade_out": [13, 18]
	},
	{
		"cell": 32,
		"reach": 1,
		"per_cell": 9,
		"scale": [1, 1],
		"kinds": ["far"],
		"fade_out": [105, 140]
	},
]


func after_test() -> void:
	LightInMatter.use(false)


# The formulas of the shader, one by one.


func _facing(way: Vector3, axis := Vector3.UP) -> float:
	var along := way.dot(axis)
	return 0.6366 * sqrt(maxf(1.0 - 0.23 - (1.0 - 3.0 * 0.23) * along * along, 0.0))


func _return(loss: float, sight: float, kept: float, most: float) -> float:
	return minf(1.0 + kept * loss / sight, most)


## (sent back, let through) by a blade.
func _blade(paint: float, thickness: float) -> Vector2:
	var p := clampf(paint, 0.02, 0.95)
	var e := exp((p - 1.0 / p) * 0.5 * thickness)
	return Vector2(p * (1.0 - e * e), (1.0 - p * p) * e) / (1.0 - p * p * e * e)


func _way(height: float) -> Vector3:
	return Vector3(cos(deg_to_rad(height)), sin(deg_to_rad(height)), 0.0)


func test_a_blade_never_gives_more_than_it_gets() -> void:
	for i in 101:
		for thickness: float in [0.2, 0.32, 0.8, 1.0, 3.0]:
			var both := _blade(i / 100.0, thickness)
			assert_float(both.x + both.y).is_less_equal(1.0001)
			assert_bool(is_finite(both.x) and is_finite(both.y)).is_true()


func test_the_light_given_back_to_the_high_blades_was_lost_by_the_low_ones() -> void:
	# Mean over what the eye sees of a deep meadow, blade by blade.
	for sun: float in [5.0, 11.0, 30.0, 62.0]:
		for look: float in [4.0, 15.0, 45.0, 90.0]:
			var loss := _facing(_way(sun)) / sin(deg_to_rad(sun))
			var sight := _facing(_way(look)) / sin(deg_to_rad(look))
			var seen := 0.0
			for i in 4000:
				var depth := (i + 0.5) * 0.005
				seen += sight * exp(-sight * depth) * exp(-loss * depth) * 0.005
			for kept: float in [0.0, 0.5, 0.9]:
				var total := seen * _return(loss, sight, kept, 1e9)
				assert_float(total).is_less_equal(1.001)
				assert_float(total).is_greater(kept * 0.95)


func test_the_forward_lobe_only_moves_light_around() -> void:
	for k: float in [0.5, 0.55]:
		var sum := 0.0
		for i in 2000:
			var d := 1.0 - k * (-1.0 + (i + 0.5) / 1000.0)
			sum += (1.0 - k * k) / (d * d) / 2000.0
		assert_float(sum).is_equal_approx(1.0, 0.001)


func test_shadows_drawn_by_lot_keep_the_mean() -> void:
	for i in 21:
		var share := i / 20.0
		var sum := 0.0
		for j in 1000:
			var lot := lerpf(0.05, 0.95, (j + 0.5) / 1000.0)
			sum += smoothstep(lot - 0.1, lot + 0.1, share) / 1000.0
		assert_float(sum).is_equal_approx(share, 0.05)


# Off: nothing changes.


func test_off_materials_are_those_of_always() -> void:
	LightInMatter.use(false)
	# The alpha of a corner tells how wide its blade is, for MeadowShade: the shader of always must
	# not read it, so the picture stays the same.
	assert_str(GrassRing.SHADER.code).not_contains("COLOR.a")
	var ring: GrassRing = auto_free(GrassRing.new())
	ring.setup(RINGS[1], {}, _level, _everywhere)
	for paint in ring.materials():
		assert_object(paint.shader).is_same(GrassRing.SHADER)


func test_on_only_the_blades_take_the_new_light() -> void:
	LightInMatter.use(true)
	var map := _map()
	var ring: GrassRing = auto_free(GrassRing.new())
	ring.setup(RINGS[1], {}, _level, _everywhere, null, map)
	var shaders := ring.materials().map(
		func(paint: ShaderMaterial) -> String: return paint.shader.resource_path
	)
	assert_array(shaders).contains_exactly_in_any_order(
		[GrassRing.MEADOW_SHADER, GrassRing.SHADER.resource_path]
	)
	assert_bool(GrassMeshes.is_blades("moss")).is_false()
	assert_bool(GrassMeshes.is_blades("daisy")).is_false()
	assert_bool(GrassMeshes.is_blades("fern")).is_false()
	assert_bool(GrassMeshes.is_blades("wheat")).is_true()


func test_a_blade_knows_its_two_edges() -> void:
	LightInMatter.use(true)
	var arrays := GrassMeshes.patch("mid_meadow").surface_get_arrays(0)
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var edges := {}
	for color in colors:
		edges[snappedf(color.a, 0.01)] = true
	assert_array(edges.keys()).contains_exactly_in_any_order([0.0, 0.5, 1.0])


# The shader.


func test_the_grass_that_feels_steps_still_works() -> void:
	var paint := GrassRing.meadow_material({"sway": 0.3}, {})
	var field: TouchField = auto_free(TouchField.new())
	assert_bool(field.dress(paint)).is_true()
	assert_float(paint.get_shader_parameter("sway")).is_equal_approx(0.3, 0.0001)
	var names := paint.shader.get_shader_uniform_list().map(
		func(entry: Dictionary) -> String: return entry["name"]
	)
	assert_array(names).contains(["touch_map", "meadow_map", "leaf_area", "tip_color"])


func test_the_two_grass_shaders_share_colours_wind_and_distances() -> void:
	var old := GrassRing.SHADER.code
	var new := (load(GrassRing.MEADOW_SHADER) as Shader).code
	var start := old.find("	vec3 root = ")
	var end := old.find("	v_patch = vec3(1.0);")
	assert_int(start).is_greater(0)
	assert_int(end).is_greater(start)
	assert_str(new).contains(old.substr(start, end - start))
	for line: String in [
		"wind_offset(floor(root * 1.5) / 1.5, world, v_height * v_height, sway, TIME) * shown",
		"float front = sin(run * 0.16 - TIME * 1.5",
		"world.y -= v_wave * wave_bow * 0.4 * v_height * v_height * shown;",
		"uniform vec3 light_tint = vec3(1.38, 1.30, 1.14);",
	]:
		assert_str(old).contains(line)
		assert_str(new).contains(line)


func test_the_map_and_the_shader_count_blades_the_same_way() -> void:
	var code := FileAccess.get_file_as_string(LIGHT)
	assert_str(code).contains("const float MEADOW_MOST_AREA = %.1f;" % MeadowMap.MOST_AREA)
	var grass := FileAccess.get_file_as_string(GrassRing.MEADOW_SHADER)
	assert_str(grass).contains("uniform float leaf_area = %.1f;" % MeadowMap.MOST_AREA)


# The map.


func test_taller_grass_is_thicker_and_thins_out_toward_a_road() -> void:
	var map := _map()
	assert_float(map.top(0.95, 1.0)).is_greater(map.top(0.05, 1.0))
	assert_float(map.top(0.95, 0.2)).is_less(map.top(0.95, 1.0))
	assert_float(map.area(0.95, 1.0)).is_between(0.3, MeadowMap.MOST_AREA)
	assert_float(map.area(0.95, 0.0)).is_equal(0.0)
	# Moss is no standing grass.
	assert_float(map.area(0.5, 1.0)).is_less(map.area(0.95, 1.0) * 0.5)
	assert_vector(map.soil_seen).is_equal(Vector2(13, 140))


func test_the_ground_is_read_like_the_grass_grows() -> void:
	var side := 64
	var region := Terrain3DRegion.new()
	region.region_size = side
	var heights := Image.create_empty(side, side, false, Image.FORMAT_RF)
	var controls := Image.create_empty(side, side, false, Image.FORMAT_RF)
	var bits := PackedInt32Array()
	bits.resize(side * side)
	for i in bits.size():
		# A road down the middle, painted; the rest follows the slope of the ground.
		var on_road := absi(i % side - 32) < 4
		bits[i] = 0xFF << MeadowMap.BLEND_SHIFT if on_road else MeadowMap.AUTO_BIT
		var cliff := maxf(i % side - 50.0, 0.0) * 2.0
		heights.set_pixel(i % side, i / side, Color(cliff if i / side < 60 else -5.0, 0, 0))
	controls.set_data(side, side, false, Image.FORMAT_RF, bits.to_byte_array())
	region.height_map = heights
	region.control_map = controls
	var map := _map()
	var image := map._read_region(region, Vector2i.ZERO, -1.0)
	assert_float(image.get_pixel(32, 20).r).is_equal(0.0)
	assert_float(image.get_pixel(55, 20).r).is_equal(0.0)
	assert_float(image.get_pixel(10, 62).r).is_equal(0.0)
	var clumps := FastNoiseLite.new()
	clumps.seed = RINGS[1]["seed"]
	clumps.frequency = 1.0 / 14.0
	for at: Vector2i in [Vector2i(10, 20), Vector2i(20, 40), Vector2i(45, 5)]:
		var wanted := map.area(clumps.get_noise_2d(at.x, at.y) * 0.5 + 0.5, 1.0)
		var got := image.get_pixelv(at).r * MeadowMap.MOST_AREA
		assert_float(got).is_equal_approx(wanted, 0.05)


# The ground.


func test_the_ground_takes_the_shade_only_where_its_shader_is_known() -> void:
	var known := (
		TerrainQuality.STORYBOOK_HEAD
		+ TerrainQuality.MEADOW_VERTEX_AT
		+ TerrainQuality.STORYBOOK_PAINT
		+ TerrainQuality.MEADOW_AO_AT
		+ TerrainQuality.STORYBOOK_LIGHT
	)
	var shaded := TerrainQuality.under_grass(known)
	for piece: String in [
		TerrainQuality.MEADOW_HEAD,
		TerrainQuality.MEADOW_VERTEX,
		TerrainQuality.MEADOW_PAINT,
		TerrainQuality.MEADOW_LIGHT
	]:
		assert_int(shaded.count(piece)).is_equal(1)
	# Nothing is read twice, and nothing per pixel.
	assert_int(shaded.count("textureLod(meadow_map")).is_equal(1)
	assert_str(TerrainQuality.under_grass("shader_type spatial;")).is_equal("shader_type spatial;")


func _map() -> MeadowMap:
	var map := MeadowMap.new(RINGS, 64.0)
	map.set_image(Image.create_empty(64, 64, false, Image.FORMAT_R8))
	return map


func _level(_x: float, _z: float) -> float:
	return 0.0


func _everywhere(_x: float, _z: float) -> float:
	return 1.0


func test_the_turf_of_a_hill_holds_on_steeper_banks_and_only_there() -> void:
	var hill := Vector3(-400.0, -370.0, 80.0)
	assert_vector(MeadowMap.flat_at(-400.0, -300.0, hill)).is_equal(MeadowMap.TURF_FLAT)
	assert_vector(MeadowMap.flat_at(-400.0, -280.0, hill)).is_equal(MeadowMap.FLAT)
	# A land without such a hill keeps the usual slopes, even at its centre.
	assert_vector(MeadowMap.flat_at(0.0, 0.0, Vector3.ZERO)).is_equal(MeadowMap.FLAT)
