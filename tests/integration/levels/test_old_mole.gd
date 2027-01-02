## The old mole finished (D-132, D-136): every grey piece it replaces exists, and what floats by the
## breach follows the sea with its hawser made fast at both ends.
extends GdUnitTestSuite

const LEVEL := "res://src/levels/narrows_porto/zone/narrows_wider.tscn"
## Low and high water on a spring tide (D-141).
const LOW := -1.47
const HIGH := 0.67
## What the swell may add inside the mole (m).
const SWELL := 0.7
## The float may not lie where ships do: in front of the landing stairs, this far (m).
const BERTH := Vector2(14.0, 55.0)
const CLEAR := 15.0

var _level: NarrowsWider
var _mole: OldMole


func before() -> void:
	_level = load(LEVEL).instantiate()
	_level.with_player = false
	add_child(_level)
	_mole = _level.get_node("Molo")


func after() -> void:
	_level.free()


func test_it_takes_the_place_of_grey_pieces_that_exist() -> void:
	var names := {}
	for piece: Dictionary in _level.data["pezzi"]:
		names[piece["nome"]] = true
	for title in _mole.replaces:
		assert_bool(names.has(title)).override_failure_message("no piece " + title).is_true()


func test_every_surface_has_its_material() -> void:
	for mesh: MeshInstance3D in _mole.find_children("*", "MeshInstance3D", true, false):
		if mesh.name.begins_with(FinishedCorner.SHADOW):
			continue
		for i in mesh.mesh.get_surface_count():
			assert_object(mesh.get_active_material(i)).is_not_null()


func test_the_barrels_follow_the_tide() -> void:
	var still := _mole.sea.level
	for tide: float in [LOW, HIGH]:
		_mole.sea.level = tide
		for frame in 3:
			await get_tree().process_frame
		for afloat in _mole.floats():
			assert_float(afloat.global_position.y).is_equal_approx(tide, SWELL)
	_mole.sea.level = still


func test_the_hawser_runs_from_the_ring_to_the_cleat() -> void:
	var ring := Vector3(1.0, 2.0, 3.0)
	var cleat := Vector3(2.5, -0.5, 1.0)
	var pose := OldMole.hawser_pose(ring, cleat)
	assert_vector(pose * Vector3.ZERO).is_equal_approx(ring, Vector3.ONE * 0.001)
	assert_vector(pose * Vector3.BACK).is_equal_approx(cleat, Vector3.ONE * 0.001)


func test_the_boulders_leave_the_berth_free() -> void:
	for afloat in _mole.floats():
		var at := Vector2(afloat.global_position.x, afloat.global_position.z)
		assert_float(at.distance_to(BERTH)).is_greater(CLEAR)
