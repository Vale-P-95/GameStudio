## The shade field of the meadow: its window, its light and the patches of the shaders.
extends GdUnitTestSuite

const Shade := preload("res://src/rendering/meadow_shade.gd")
const ShadeMap := preload("res://src/rendering/meadow_shade_map.gd")
const Code := preload("res://src/rendering/meadow_shade_code.gd")


func test_the_window_stays_until_the_viewer_has_walked_a_stride() -> void:
	var here := ShadeMap.first_cell(Vector2(100.0, 40.0), 0)
	assert_vector(ShadeMap.first_cell(Vector2(101.0, 39.0), 0)).is_equal(here)
	var there := ShadeMap.first_cell(Vector2(104.0, 40.0), 0)
	assert_vector(there - here).is_equal(Vector2i(32, 0))


func test_the_window_is_centred_on_the_viewer() -> void:
	for layer in ShadeMap.CELLS.size():
		var cell: float = ShadeMap.CELLS[layer]
		var middle := Vector2(ShadeMap.first_cell(Vector2(-33.0, 71.0), layer)) * cell
		middle += Vector2.ONE * ShadeMap.SIDE * cell * 0.5
		assert_float(middle.distance_to(Vector2(-33.0, 71.0))).is_less(ShadeMap.STRIDES[layer])


func test_the_push_fills_what_the_shader_declares() -> void:
	var map: ShadeMap = auto_free(ShadeMap.new())
	map._patches = {"patch_metres": 70.0, "bare_strength": 0.5}
	map._sun = Vector3(0.6, 0.6, 0.5).normalized()
	map._land = 256.0
	map._firsts.assign([Vector2i.ZERO, Vector2i.ZERO])
	var push := map._push(1)
	assert_int(push.size()).is_equal(64)
	assert_int(push.decode_s32(48)).is_equal(1)
	assert_float(push.decode_float(52)).is_equal_approx(map.swell, 1e-5)
	assert_float(push.decode_float(60)).is_equal_approx(map.high, 1e-5)


func test_the_grass_shader_still_has_the_lines_it_works_on() -> void:
	var code: String = GrassRing.SHADER.code
	assert_bool(Code.fits_grass(code)).is_true()
	var out := Code.grass(code)
	assert_str(out).contains(Code.INCLUDE)
	assert_str(out).contains(Code.TONED)
	assert_str(Code.grass(out)).is_equal(out)
	assert_str(Code.grass("void vertex() {}")).is_equal("void vertex() {}")


func test_the_ground_goes_back_to_what_it_was() -> void:
	var code := (
		"varying vec3 v_vertex;\nvarying vec3 v_camera_pos;\n"
		+ "void fragment() {\n\tROUGHNESS = roughness;\n}\n"
		+ TerrainQuality.STORYBOOK_LIGHT
	)
	var out := Code.ground(code)
	assert_str(out).contains("lit *= ")
	assert_str(Code.without_ground(out)).is_equal(code)


func test_the_ground_works_with_the_horizon_shadows_too() -> void:
	var code := (
		"varying vec3 v_vertex;\nvarying vec3 v_camera_pos;\n"
		+ "void fragment() {\n\tROUGHNESS = roughness;\n}\n"
		+ TerrainQuality.STORYBOOK_LIGHT
	)
	var both := Code.ground(HorizonShadowCode.patched(code))
	assert_str(both).contains(HorizonShadowCode.INCLUDE)
	assert_str(both).contains(Code.INCLUDE)
	assert_bool(HorizonShadowCode.fits(Code.ground(code))).is_true()


func test_changing_the_shader_keeps_the_parameters() -> void:
	var material := GrassRing.make_material({"freshness": 0.4}, {})
	var before := Shade.dress([material] as Array[ShaderMaterial])
	assert_float(material.get_shader_parameter("freshness")).is_equal_approx(0.4, 1e-5)
	assert_object(before[material]).is_same(GrassRing.SHADER)
	Shade.change_shader(material, before[material])
	assert_object(material.shader).is_same(GrassRing.SHADER)


func test_the_clumps_are_those_the_ring_plants_by() -> void:
	var ring: GrassRing = auto_free(GrassRing.new())
	var flat := func(_x: float, _z: float) -> float: return 0.0
	ring.setup({"cell": 4, "reach": 1, "kinds": ["far"], "seed": 3}, {}, flat, flat)
	var image := ring.clump_image(16)
	var noise := ring._patches
	assert_float(image.get_pixel(3, 12).r).is_equal_approx(
		noise.get_noise_2d(-5.0, 4.0) * 0.5 + 0.5, 0.01
	)


func test_each_technique_leaves_the_ground_without_touching_the_other() -> void:
	var code := (
		"varying vec3 v_vertex;\nvarying vec3 v_camera_pos;\n"
		+ "void fragment() {\n\tROUGHNESS = roughness;\n}\n"
		+ TerrainQuality.STORYBOOK_LIGHT
	)
	var horizon := HorizonShadowCode.patched(code)
	assert_str(Code.without_ground(Code.ground(horizon))).is_equal(horizon)
	var meadow := Code.ground(code)
	assert_str(HorizonShadowCode.unpatched(HorizonShadowCode.patched(meadow))).is_equal(meadow)
	assert_str(HorizonShadowCode.unpatched(Code.ground(horizon))).is_equal(meadow)


func test_the_blades_take_the_horizon_shadows_and_give_them_back() -> void:
	var grass := Code.grass(GrassRing.SHADER.code)
	var both := HorizonShadowCode.dressed(grass)
	assert_str(both).contains(HorizonShadowCode.INCLUDE)
	assert_str(HorizonShadowCode.unpatched(both)).is_equal(grass)


## The shader widens a blade seen from its side: it must read in the mesh how wide the blade is.
func test_the_edges_of_a_blade_tell_its_width() -> void:
	for kind: String in ["meadow", "mid_meadow", "far"]:
		var arrays := GrassMeshes.patch(kind).surface_get_arrays(0)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for corner in 6:
			var a := index[corner * 3]
			var b := index[corner * 3 + 1]
			if colors[a].r > 0.0 or colors[b].r > 0.0:
				continue
			var way := Vector3(-normals[a].z, 0.0, normals[a].x).normalized()
			var half := (points[b] - points[a]) * 0.5
			var told := (colors[b].a * 2.0 - 1.0) * GrassMeshes.EDGE_SPAN
			assert_float(half.dot(way)).append_failure_message(kind).is_equal_approx(told, 0.0008)
			assert_float(half.length()).is_equal_approx(absf(told), 0.0008)
