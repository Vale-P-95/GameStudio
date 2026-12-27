## The turf that creeps into the border of a pavement (LandGround.fray_edges) and the shrubs of
## Floe that stand in bare shingle, not on the snow.
extends GdUnitTestSuite

const SLABS := 2
const AREA := Rect2(10, 10, 20, 20)
const FLOE_DRESSING := "res://src/levels/floe/data/floe_dressing.json"

var _terrain: Terrain3D
var _ground: LandGround


func before_test() -> void:
	_terrain = auto_free(Terrain3D.new())
	add_child(_terrain)
	_terrain.data.add_region_blankp(Vector3(32, 0, 32))
	for x in 64:
		for z in 64:
			_terrain.data.set_control_auto(Vector3(x, 0, z), true)
	_ground = auto_free(LandGround.new())
	_ground._terrain = _terrain
	_pave(AREA)


func _pave(area: Rect2) -> void:
	for x in range(int(area.position.x), int(area.end.x) + 1):
		for z in range(int(area.position.y), int(area.end.y) + 1):
			_ground.paint_point(Vector2(x, z), SLABS, 1.0)


func _paint_at(x: int, z: int) -> float:
	var spot := Vector3(x, 0, z)
	return 0.0 if _terrain.data.get_control_auto(spot) else _terrain.data.get_control_blend(spot)


func test_the_turf_creeps_in_only_at_the_rim() -> void:
	_ground.fray_edges([AREA], [SLABS])
	var worn := 0
	var loose := 0
	for z in range(10, 31):
		worn += 1 if _paint_at(10, z) < 0.99 else 0
		loose += 1 if _paint_at(9, z) > 0.0 else 0
		assert_float(_paint_at(8, z)).is_equal(0.0)
	assert_int(worn).is_greater(15)
	assert_int(loose).is_between(1, 20)
	assert_float(_paint_at(20, 20)).is_equal_approx(1.0, 0.01)


func test_two_pavements_that_meet_stay_whole() -> void:
	var beside := Rect2(31, 10, 10, 20)
	_pave(beside)
	_ground.fray_edges([AREA, beside], [SLABS])
	for z in range(12, 29):
		assert_float(_paint_at(30, z)).is_equal_approx(1.0, 0.01)
		assert_float(_paint_at(31, z)).is_equal_approx(1.0, 0.01)


func test_every_shrub_with_bare_roots_grows_on_the_floe() -> void:
	var text := FileAccess.get_file_as_string(FLOE_DRESSING)
	for rule: String in FloeWorld.BARED:
		assert_str(text).contains('"id": "%s"' % rule)
