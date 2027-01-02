extends GdUnitTestSuite
## The last step of the little town of the Levante (greybox) with Wren's real controller: the yard
## of the guards, the house of the tide and the high gate.

const Visit := preload("res://tests/integration/levels/town_visit.gd")
const NEW_WAYS: Array[String] = [
	"Cortile d'armi", "Casa della marea", "Corte della porta e belvedere"
]
const BOARDING := "Cortile d'armi: l'abbordaggio"
const CAMERA_NEAR := 1.2
## From the heath to the gate, and from the court to it.
const OUTSIDE := Vector3(133.0, 34.0, -96.0)
const COURT := Vector3(148.0, 34.0, -96.0)
## Places of the heath from which she runs at the wall, and where to.
const ASSAULTS: Array[Array] = [
	[Vector3(135.5, 34.0, -90.5), Vector3.RIGHT],
	[Vector3(135.5, 34.0, -102.5), Vector3.RIGHT],
	[Vector3(165.0, 34.0, -104.0), Vector3.BACK],
	[Vector3(176.0, 34.0, -93.0), Vector3.LEFT],
]
const STEP := 1.0 / 60.0

var _visit: Visit
var _level: NarrowsTown


func before() -> void:
	_visit = Visit.new(self)
	_level = _visit.level


func after() -> void:
	_visit.end()


func before_test() -> void:
	_level._gate_is_open = false
	_level.town.bring(LevanteTown.State.AWAY)
	await _visit.begin_again()


## Runs at what is in front of her, jumping and holding on wherever she can. Where she gets.
func _storm(from: Vector3, way: Vector3, ticks: int) -> Vector3:
	var wren := _visit.wren_at(from)
	wren.camera_rig.yaw = MovementMath.yaw_of(way)
	await PhysicsTicks.run(self, 20)
	wren.input.move = Vector2(0.0, -1.0)
	wren.input.sprint = true
	for i in ticks:
		wren.input.jump_pressed = i % 40 == 30
		await get_tree().physics_frame
	wren.input.jump_pressed = false
	wren.input.move = Vector2.ZERO
	await PhysicsTicks.run(self, 60)
	var at := wren.global_position
	wren.free()
	return at


func test_the_high_gate_keeps_out_who_comes_from_the_heath() -> void:
	var at := await _storm(OUTSIDE, Vector3.RIGHT, 300)
	assert_bool(_level.high_gate.is_open).is_false()
	assert_float(at.x).is_less(_level.high_gate.global_position.x)
	assert_float(at.y).is_equal_approx(OUTSIDE.y, 0.3)


func test_nobody_climbs_the_wall_beside_the_gate() -> void:
	for assault in ASSAULTS:
		var from: Vector3 = assault[0]
		var at := await _storm(from, assault[1], 240)
		var words := "da %s e' arrivata in %s" % [from, at]
		assert_float(at.y).override_failure_message(words).is_less(from.y + 1.0)
		assert_float(at.distance_to(from)).override_failure_message(words).is_between(1.0, 8.0)


func test_the_gate_opens_from_inside_and_stays_open() -> void:
	var at := await _storm(COURT, Vector3.LEFT, 240)
	assert_bool(_level.high_gate.is_open).is_true()
	assert_float(at.x).is_less(_level.high_gate.global_position.x - 1.0)
	_level.town.bring(LevanteTown.State.AWAY)
	assert_object(_level.high_gate).is_null()
	_level.town.bring(LevanteTown.State.WHOLE)
	assert_bool(_level.high_gate.is_open).is_true()


func test_her_sword_bends_the_straw_and_it_comes_back() -> void:
	assert_int(_level.posts.size()).is_equal(3)
	var post := _level.posts[0]
	var wren := _visit.wren_at(post.global_position + Vector3.LEFT * 1.4)
	wren.camera_rig.yaw = MovementMath.yaw_of(Vector3.RIGHT)
	await PhysicsTicks.run(self, 60)
	wren.input.move = Vector2(0.0, -1.0)
	await PhysicsTicks.run(self, 8)
	wren.input.move = Vector2.ZERO
	await PhysicsTicks.run(self, 20)
	wren.input.attack_light_pressed = true
	await get_tree().physics_frame
	wren.input.attack_light_pressed = false
	var farthest := 0.0
	var played := 0.0
	while played < 1.0:
		await get_tree().physics_frame
		played += Engine.time_scale / Engine.physics_ticks_per_second
		farthest = maxf(farthest, post.tilt.x)
	assert_float(rad_to_deg(farthest)).is_between(1.0, 25.0)
	await PhysicsTicks.run(self, 240)
	assert_bool(post.is_at_rest()).is_true()
	wren.free()


func test_she_boards_the_mock_bulwark() -> void:
	var outcome := await _visit.climb(BOARDING)
	assert_str(outcome.fault).is_empty()
	assert_bool(outcome.vaulted).is_true()
	assert_float(outcome.eye).is_greater(CAMERA_NEAR)


## The basket is up whenever the ford is shut, and down when she can cross.
func test_the_basket_says_whether_the_ford_is_open() -> void:
	var bed: float = _level.data["guado"][-1][1]
	for corner: Array in _level.data["guado"]:
		bed = minf(bed, corner[1])
	for tide: String in HarbourTide.levels:
		_level.set_tide(tide)
		for i in 600:
			_level.tide_signs._physics_process(STEP)
		var shut: bool = HarbourTide.levels[tide] - bed > 1.2
		assert_bool(_level.tide_signs.warns()).override_failure_message(tide).is_equal(shut)
		var tall := (
			_level.tide_signs.basket_height()
			- _level.point_of(_level.data["segni_della_marea"]["cesto"][0]).y
		)
		assert_bool(tall > 5.0).override_failure_message(tide).is_equal(shut)


func test_the_mark_goes_up_metre_for_metre_with_the_sea() -> void:
	var heights: Array[float] = []
	for tide: String in ["bassa viva", "alta viva"]:
		_level.set_tide(tide)
		for i in 300:
			_level.tide_signs._physics_process(STEP)
		heights.append(_level.tide_signs.mark_height())
	var sea := HarbourTide.levels["alta viva"] - HarbourTide.levels["bassa viva"]
	assert_float(heights[1] - heights[0]).is_equal_approx(sea, 0.01)


## They stand high above the sea: no tide changes anything for her there.
func test_the_new_places_are_open_with_every_tide() -> void:
	for tide: String in ["bassa viva", "alta viva"]:
		for title in NEW_WAYS:
			var way: Array = _level.data["percorsi"][title]["punti"]
			var outcome := await _visit.walk_with_tide(way, tide)
			var words := "%s, %s: %s" % [title, tide, outcome.fault]
			assert_str(outcome.fault).override_failure_message(words).is_empty()
			assert_int(outcome.given_back).override_failure_message(words).is_equal(0)
			assert_int(outcome.reached).override_failure_message(words).is_equal(way.size())
