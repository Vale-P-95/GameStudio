extends GdUnitTestSuite
## Boat, raft and landings with the tide, with Wren's real controller: she goes aboard and ashore at
## the lowest water the raft floats in and at full water, and without the tide nothing is changed.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const NOON := "narrows_noon"
const DUSK := "narrows_dusk"
const LONGEST := 900
const REACHED := 0.35
const HELD := 12
const PRESS_EVERY := 9
## The moment of the sea every test starts from (s).
const FIRST_WAVE := 0.0

var _level: NarrowsZone
var _works: TideWorks


func before() -> void:
	_level = LEVEL.instantiate()
	add_child(_level)
	await PhysicsTicks.run(self, 20)
	_works = _level.get_node("Marea")
	_level.player.read_device_input = false
	_sea().set_process(false)
	get_tree().physics_frame.connect(_tick_the_sea)


func after() -> void:
	get_tree().physics_frame.disconnect(_tick_the_sea)
	_level.free()


## The sea keeps its clock by the drawn frames. Here it goes by the physics ticks: on a slow machine
## many ticks would meet the same still wave and then a jump, and every run another moment of it.
func _tick_the_sea() -> void:
	_sea()._process(1.0 / Engine.physics_ticks_per_second)


func before_test() -> void:
	_sea().time = FIRST_WAVE
	_level.tide.active = true
	_level.show_light(NOON)
	_level.player.input.move = Vector2.ZERO
	_level.player.input.interact_held = false
	await PhysicsTicks.run(self, 5)


func _sea() -> HarbourSea:
	return _level.get_node("Sea")


func _raft() -> ZoneCarrier:
	return _level.carriers[1]


## Walks her through `corners`; with `leaps` she jumps where something holds her. Where she stopped,
## or nothing.
func _walk(corners: Array[Vector3], leaps := false) -> String:
	var wren := _level.player
	for corner in corners:
		var nearest := INF
		var held := 0
		var there := false
		for tick in LONGEST:
			var way := (corner - wren.global_position) * Vector3(1.0, 0.0, 1.0)
			if way.length() < REACHED:
				there = true
				break
			wren.camera_rig.yaw = MovementMath.yaw_of(way)
			wren.input.move = Vector2(0.0, -1.0)
			held = 0 if way.length() < nearest - 0.02 else held + 1
			nearest = minf(nearest, way.length())
			wren.input.jump_pressed = leaps and held > HELD and held % PRESS_EVERY == 0
			await get_tree().physics_frame
		wren.input.move = Vector2.ZERO
		wren.input.jump_pressed = false
		if not there:
			return "verso %s ferma in %s" % [corner, wren.global_position]
	await PhysicsTicks.run(self, 20)
	return ""


## She holds the key and hauls until the raft is at `stop`. The seconds it took.
func _ride(stop: Vector3) -> float:
	return await _haul(stop, false)


## Hauls the raft to `stop`, tapping the key while the water goes her way if `in_time`.
func _haul(stop: Vector3, in_time: bool) -> float:
	var wren := _level.player
	var ferry := _works.ferry
	var took := INF
	for tick in 1800:
		var taps := in_time and ferry.is_hauled and ferry.water_with(ferry.heading) > 0.0
		wren.input.interact_held = not (taps and tick % 20 < 3)
		await get_tree().physics_frame
		if absf(_raft().place().x - stop.x) < 0.1 and not ferry.is_hauled:
			took = tick / 60.0
			break
	wren.input.interact_held = false
	await PhysicsTicks.run(self, 30)
	return took


## Brings the raft to the shore where she waits.
func _call_raft(far: bool) -> void:
	_raft().freed = true
	_works.ferry.moor(far)
	await PhysicsTicks.run(self, 3)


func test_without_the_tide_everything_stands_as_before() -> void:
	_level.tide.active = false
	await PhysicsTicks.run(self, 3)
	var crane: HarbourCrane = _level.get_node("Gru")
	assert_bool(_works.visible).is_false()
	assert_bool(_level.get_node("Pontile").visible).is_true()
	assert_float(crane.hold_floor).is_equal_approx(0.56, 0.0001)
	assert_float(crane.boat_rim).is_equal_approx(2.0, 0.0001)
	assert_float(_raft().near.y).is_equal_approx(0.3, 0.0001)
	assert_float(_raft().far.y).is_equal_approx(0.3, 0.0001)
	for shape in _works._without:
		assert_bool(shape.disabled).is_false()
	for shape in _works._with:
		assert_bool(shape.disabled).is_true()


func test_the_basket_comes_down_on_the_boards_of_the_hold() -> void:
	var crane: HarbourCrane = _level.get_node("Gru")
	for light: String in [NOON, DUSK]:
		_level.show_light(light)
		await PhysicsTicks.run(self, 5)
		crane._wind(-100.0)
		var keel := _works.hull.place.origin.y
		assert_float(crane._bottom()).is_between(keel + 0.15, keel + 0.35)


func test_she_goes_in_and_out_of_the_hold_dry_and_afloat() -> void:
	for light: String in [NOON, DUSK]:
		_level.show_light(light)
		_level.get_node("Gru")._wind(100.0)
		_level._put(Vector3(8.3, 0.1, 6.2), 0.0)
		await PhysicsTicks.run(self, 20)
		for goal: Vector3 in [Vector3(8.3, 0.0, 3.2), Vector3(8.3, 0.0, 6.2)]:
			var fault := await _walk([goal], true)
			assert_str(fault).override_failure_message("%s: %s" % [light, fault]).is_empty()
	assert_float(_level.player.global_position.y).is_less(0.3)


func test_she_takes_the_raft_both_ways_at_every_water_it_floats_in() -> void:
	var high := HarbourTide.levels["alta viva"]
	for level: float in [TideWorks.RAFT_SAILS + 0.01, -0.3, 0.2, high]:
		_sea().level = level
		await _call_raft(true)
		_level._put(Vector3(1.5, 0.1, 6.5), 0.0)
		await PhysicsTicks.run(self, 20)
		# Up the steps of the beach, along the deck, down to the raft.
		var out := await _walk(
			[Vector3(-3.5, 0, 6.3), Vector3(-7.6, 0, 6.0), Vector3(-10.9, 0, 5.9)], true
		)
		assert_str(out).override_failure_message("sale, mare %.2f: %s" % [level, out]).is_empty()
		assert_bool(_raft().carries(_level.player.global_position)).is_true()
		await _ride(_raft().near)
		assert_bool(_raft().carries(_level.player.global_position)).is_true()
		var off := await _walk([Vector3(-25.3, 0, 5.9), Vector3(-29.0, 0, 6.0)], true)
		assert_str(off).override_failure_message("scende, mare %.2f: %s" % [level, off]).is_empty()
		# And back.
		var again := await _walk([Vector3(-25.3, 0, 5.9), Vector3(-22.4, 0, 5.9)], true)
		(
			assert_str(again)
			. override_failure_message("torna, mare %.2f: %s" % [level, again])
			. is_empty()
		)
		await _ride(_raft().far)
		var home := await _walk([Vector3(-7.6, 0, 6.0), Vector3(1.0, 0, 6.3)], true)
		(
			assert_str(home)
			. override_failure_message("a riva, mare %.2f: %s" % [level, home])
			. is_empty()
		)


func test_she_walks_onto_the_landings_without_jumping() -> void:
	_level._put(Vector3(1.5, 0.1, 6.0), 0.0)
	await PhysicsTicks.run(self, 20)
	var up := await _walk([Vector3(-3.5, 0, 6.0), Vector3(-7.6, 0, 6.5), Vector3(-8.9, 0, 6.45)])
	assert_str(up).override_failure_message(up).is_empty()
	var down := await _walk([Vector3(-7.6, 0, 6.3), Vector3(1.0, 0, 6.0)])
	assert_str(down).override_failure_message(down).is_empty()
	_level._put(Vector3(-29.5, 0.7, 6.0), 0.0)
	await PhysicsTicks.run(self, 20)
	var reef := await _walk(
		[Vector3(-26.0, 0, 6.0), Vector3(-24.5, 0, 6.6), Vector3(-29.5, 0, 6.0)]
	)
	assert_str(reef).override_failure_message(reef).is_empty()


func test_aground_the_raft_does_not_leave() -> void:
	await _call_raft(true)
	assert_bool(_raft().aground).is_true()
	_level._put(_raft().place() + Vector3.UP * 0.1, 0.0)
	_level.player.input.interact_held = true
	await PhysicsTicks.run(self, 120)
	_level.player.input.interact_held = false
	assert_bool(_raft().is_moving()).is_false()
	assert_bool(_raft().carries(_level.player.global_position)).is_true()


func test_deck_and_wren_stay_over_the_water() -> void:
	_level.show_light(DUSK)
	await PhysicsTicks.run(self, 5)
	assert_float(_raft().height()).is_greater(_sea().level + 0.5)
	assert_float(TideWorks.DECK).is_greater(_sea().level + 0.25)
	assert_float(_works._boat.position.y).is_greater(0.1)


## How far the boat swings in `seconds`: up and down (m), pitch and roll (rad).
func _swings(seconds: float) -> Vector3:
	var low := Vector3.INF
	var high := -Vector3.INF
	for tick in int(seconds * 60.0):
		await get_tree().physics_frame
		var at := _works.hull.place
		var now := Vector3(at.origin.y, at.basis.x.y, at.basis.z.y)
		low = low.min(now)
		high = high.max(now)
	return high - low


func test_the_boat_rides_the_waves_and_rougher_seas_move_it_more() -> void:
	_level.show_light(DUSK)
	_level._put(Vector3(8.3, 0.1, 7.5), 0.0)
	var fair := _sea().swell
	await PhysicsTicks.run(self, 60)
	var calm := await _swings(12.0)
	# The pitch against no swell at all: the short waves alone already lift it as much.
	_sea().swell = 0.0
	await PhysicsTicks.run(self, 240)
	var still := await _swings(12.0)
	_sea().swell = fair * 2.0
	await PhysicsTicks.run(self, 60)
	var rough := await _swings(12.0)
	_sea().swell = fair
	assert_float(calm.x).is_greater(0.02)
	assert_float(calm.y).is_greater(0.005)
	assert_float(rough.y).is_greater(still.y * 1.3)
	assert_float(rough.length()).is_less(1.2)
	for line in _works._lines:
		assert_int(line.get_surface_count()).is_equal(1)
	var off := _works.hull.place.origin - Vector3(TideWorks.BOAT.x, 0.0, TideWorks.BOAT.y)
	assert_float(Vector2(off.x, off.z).length()).is_less(1.5)


## How much it leans on the whole: the short waves rock it without the swell too.
func _mean_lean() -> float:
	var sum := 0.0
	for tick in 480:
		await get_tree().physics_frame
		sum += _works.hull.place.basis.z.y
	return sum / 480.0


func test_she_stays_aboard_and_the_boat_leans_under_her() -> void:
	_level.show_light(DUSK)
	_sea().swell = 0.0
	_works._start()
	await PhysicsTicks.run(self, 240)
	var before := await _mean_lean()
	_level._put(Vector3(8.3, 1.0, 3.75), 0.0)
	await PhysicsTicks.run(self, 120)
	var leans := before - await _mean_lean()
	assert_float(leans).is_between(0.01, 0.2)
	_sea().swell = 0.44
	await PhysicsTicks.run(self, 600)
	_sea().swell = 0.22
	var at := _works.hull.place.affine_inverse() * _level.player.global_position
	assert_float(absf(at.x)).is_less(TideWorks.BOAT_HALF.x)
	assert_float(absf(at.z)).is_less(TideWorks.BOAT_HALF.y)
	assert_float(at.y).is_between(0.0, 1.0)


## At full water, with the sea of every day.
func _at_full_water(far: bool) -> void:
	_sea().level = HarbourTide.levels["alta viva"]
	await _call_raft(far)


func test_nobody_hauls_and_the_raft_stays_at_its_landing() -> void:
	await _at_full_water(true)
	_level._put(_raft().place() + Vector3.UP * 0.1, 0.0)
	await PhysicsTicks.run(self, 600)
	assert_float(absf(_raft().place().x - _raft().far.x)).is_less(0.15)
	assert_bool(_raft().carries(_level.player.global_position)).is_true()


func test_a_crossing_takes_eight_to_ten_seconds_and_the_waves_can_shorten_it() -> void:
	await _at_full_water(true)
	_level._put(_raft().place() + Vector3.UP * 0.1, 0.0)
	await PhysicsTicks.run(self, 30)
	var steady := 0.0
	var timed := 0.0
	for stop: Vector3 in [_raft().near, _raft().far]:
		var took := await _haul(stop, false)
		assert_float(took).is_between(8.0, 10.6)
		steady += took
	for stop: Vector3 in [_raft().near, _raft().far]:
		timed += await _haul(stop, true)
	assert_float(timed).is_less(steady - 0.8)


func test_let_go_in_the_middle_it_glides_and_slows_down() -> void:
	await _at_full_water(true)
	# Without swell: a wave running her way would push the raft again while it glides.
	var fair := _sea().swell
	_sea().swell = 0.0
	var wren := _level.player
	_level._put(_raft().place() + Vector3.UP * 0.1, 0.0)
	await PhysicsTicks.run(self, 30)
	wren.input.interact_held = true
	await PhysicsTicks.run(self, 240)
	wren.input.interact_held = false
	await PhysicsTicks.run(self, 30)
	var fast := absf(_works.ferry.raft.speed.x)
	var from := _raft().place().x
	assert_bool(_works.ferry.is_hauled).is_false()
	assert_float(fast).is_greater(0.5)
	await PhysicsTicks.run(self, 180)
	assert_float(absf(_works.ferry.raft.speed.x)).is_less(fast * 0.75)
	assert_float(from - _raft().place().x).is_greater(0.6)
	_sea().swell = fair
	# She is free to walk, and can go on from there.
	assert_int(wren.state).is_equal(Player.State.MOVE)
	assert_float(await _haul(_raft().near, false)).is_less(9.0)


func test_from_either_shore_she_brings_it_over() -> void:
	await _at_full_water(true)
	for shore in 2:
		_level._put(RaftFerry.SHORES[shore] + Vector3.UP * 0.1, 0.0)
		await PhysicsTicks.run(self, 30)
		assert_int(_works.ferry.shore_of(_level.player.global_position)).is_equal(shore)
		var took := await _haul(_raft().far if shore == 1 else _raft().near, false)
		assert_float(took).is_less(10.6)
		assert_float(_level.player.global_position.y).is_greater(TideWorks.DECK - 0.1)


func test_a_rough_sea_tilts_the_raft_more_and_keeps_her_aboard() -> void:
	var swings: Array[float] = []
	var fair := _sea().swell
	for swell: float in [fair, fair * 2.0]:
		await _at_full_water(true)
		_sea().swell = swell
		# The same waves for both, one only higher than the other.
		_sea().time = FIRST_WAVE
		_level._put(_raft().place() + Vector3.UP * 0.1, 0.0)
		await PhysicsTicks.run(self, 60)
		var most := 0.0
		var leans := 0.0
		_level.player.input.interact_held = true
		for tick in 420:
			await get_tree().physics_frame
			var lean := _works.ferry.raft.place.basis.x.y
			most = maxf(most, absf(lean))
			leans += lean * lean
		_level.player.input.interact_held = false
		assert_bool(_raft().carries(_level.player.global_position)).is_true()
		assert_float(most).is_less(0.35)
		swings.append(sqrt(leans / 420.0))
	_sea().swell = fair
	# On the whole crossing, not the highest wave of each.
	assert_float(swings[1]).is_greater(swings[0] * 1.2)
