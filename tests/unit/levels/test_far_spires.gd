## The middle distance of Eight Vales (src/levels/dressing/far_spires.gd): everything stands on
## something, takes the light of the hour and stays cheap.
extends GdUnitTestSuite

const DATA := "res://src/levels/eight_vales/data/eight_vales_far.json"
const CLOUDS := 24.0
## Triangles of the whole backdrop at full detail, all sectors together: from the village about
## half of them are behind the eye and the far ones are drawn with the lighter levels of the import.
const MOST_TRIANGLES := 700000

var _rules: Dictionary
var _spires: FarSpires


func before() -> void:
	_rules = LandDressing.load_rules(DATA)


func before_test() -> void:
	_spires = auto_free(FarSpires.new())
	_spires.setup(_rules, CLOUDS)


func test_every_carved_needle_has_its_model_and_its_roots() -> void:
	var shapes: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(FarSpires.DIR + "far_needles.json")
	)
	for kind in FarSpires.SHAPES:
		assert_bool(ResourceLoader.exists(FarSpires.DIR + "far_needle_%s.glb" % kind)).is_true()
		assert_int((shapes[kind]["roots"] as Array).size()).is_greater(40)


func test_all_the_parts_are_there() -> void:
	for part: String in ["Bridges", "Fortress"]:
		assert_object(_spires.find_child(part + "*", false, false)).is_not_null()
	assert_array(_spires.find_children("Needles*", "", false, false)).is_not_empty()
	assert_array(_spires.find_children("Woods*", "", false, false)).is_not_empty()


func test_no_tree_grows_in_the_walls_of_the_fortress() -> void:
	var middle := Vector2(_rules["fortress"][0], _rules["fortress"][1])
	for woods in _spires.find_children("Woods*", "", false, false):
		var many := (woods as MultiMeshInstance3D).multimesh
		for i in many.instance_count:
			var at := many.get_instance_transform(i).origin
			assert_float(middle.distance_to(Vector2(at.x, at.z))).is_greater_equal(
				FarSpires.FORTRESS_ROOM
			)


func test_the_ends_of_the_bridges_lie_on_a_spire() -> void:
	for bridge: Array in _rules["bridges"]:
		for end: Vector2 in [Vector2(bridge[0], bridge[1]), Vector2(bridge[2], bridge[3])]:
			var held := false
			for spire: Array in _rules["spires"]:
				var near := end.distance_to(Vector2(spire[0], spire[1])) < float(spire[3])
				held = held or (near and float(spire[2]) > float(bridge[4]))
			assert_bool(held).override_failure_message("%s hangs in the air" % end).is_true()


func test_the_light_of_the_hour_reaches_rock_trees_and_masonry() -> void:
	_spires.light(&"sun_light", Color.RED)
	assert_int(_spires.materials.size()).is_equal(3)
	for paint in _spires.materials:
		assert_that(paint.get_shader_parameter("sun_light")).is_equal(Color.RED)
		assert_float(paint.get_shader_parameter("cloud_level")).is_equal(CLOUDS)


func test_the_same_seed_makes_the_same_valley() -> void:
	var again: FarSpires = auto_free(FarSpires.new())
	again.setup(_rules, CLOUDS)
	assert_int(again.get_child_count()).is_equal(_spires.get_child_count())
	for i in again.get_child_count():
		var one := (_spires.get_child(i) as MultiMeshInstance3D).multimesh
		var two := (again.get_child(i) as MultiMeshInstance3D).multimesh
		assert_int(two.instance_count).is_equal(one.instance_count)
		assert_that(two.get_instance_transform(0)).is_equal(one.get_instance_transform(0))


func test_the_backdrop_stays_light() -> void:
	var triangles := 0
	for node in _spires.get_children():
		var many := (node as MultiMeshInstance3D).multimesh
		for s in many.mesh.get_surface_count():
			var arrays := many.mesh.surface_get_arrays(s)
			var corners := (arrays[Mesh.ARRAY_INDEX] as PackedInt32Array).size()
			triangles += corners / 3 * many.instance_count
	assert_int(triangles).is_less(MOST_TRIANGLES)
