## The kit pieces that move with the wind: every part is well placed in the data of its land.
extends GdUnitTestSuite

const LANDS := [
	"hollow_plains", "stillmere", "cedar_deep", "eight_vales", "narrows", "floe", "scrivenhold"
]


func _pieces(land: String) -> Dictionary:
	var path := KitSway.DATA_DIR + land + ".json"
	return JSON.parse_string(FileAccess.get_file_as_string(path))["pieces"]


func test_every_part_is_a_box_with_a_known_way_to_move() -> void:
	for land: String in LANDS:
		var pieces := _pieces(land)
		for piece: String in pieces:
			var parts: Array = pieces[piece]
			assert_int(parts.size()).override_failure_message(piece).is_between(
				1, KitSway.MAX_PARTS
			)
			for part: Dictionary in parts:
				assert_bool(part["way"] in KitSway.WAYS).override_failure_message(piece).is_true()
				for axis in 3:
					(
						assert_float(float(part["high"][axis]))
						. override_failure_message("%s: empty box" % piece)
						. is_greater(float(part["low"][axis]))
					)


func test_no_piece_is_written_in_two_lands() -> void:
	var seen: Dictionary[String, String] = {}
	for land: String in LANDS:
		for piece: String in _pieces(land):
			(
				assert_bool(seen.has(piece))
				. override_failure_message("%s in %s and %s" % [piece, land, seen.get(piece)])
				. is_false()
			)
			seen[piece] = land


func test_every_shader_that_moves_carries_the_hook() -> void:
	for path in KitSway.HOOKED:
		var shader := load(path) as Shader
		assert_str(shader.code).contains("#ifdef KIT_SWAY")
		assert_str(KitSway.moving_shader(shader).code).starts_with("#define KIT_SWAY")


func test_the_box_of_a_piece_grows_by_the_travel_of_its_parts() -> void:
	var part := {
		"way": "hang", "low": [0, 0, 0], "high": [1, 2, 0.1], "hinge": [0.5, 2, 0], "much": 0.2
	}
	assert_float(KitSway.reach_of([part])).is_equal_approx(0.4, 0.001)


## Washing moves by its UV. A piece that only has a charm in its boxes must leave it alone, or the
## cloth outside the boxes stands still (E-184).
func test_washing_keeps_its_own_motion_unless_a_part_is_cloth() -> void:
	for piece: String in ["mountain_flag_pole", "coast_alley_laundry"]:
		var linen := ShaderMaterial.new()
		linen.shader = load(KitSway.LINEN)
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, QuadMesh.new().get_mesh_arrays())
		mesh.surface_set_material(0, linen)
		KitSway.dress(mesh, piece)
		var worn := mesh.surface_get_material(0) as ShaderMaterial
		assert_bool(worn.shader == linen.shader).is_equal(piece == "mountain_flag_pole")
