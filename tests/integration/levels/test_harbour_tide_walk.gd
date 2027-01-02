extends GdUnitTestSuite
## The harbour with its zones at the great ebb and at full water, with Wren's real controller: beach
## and wreck are never cut off, cellar and hold stay dry, no place puts her under the sea.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const NOON := "narrows_noon"
const DUSK := "narrows_dusk"
const TODAY := -0.3
## Over the bed of the strait, from the sand to the reef: the straight way, and the one by the
## landing of the raft, where the bed is a little higher.
const FORD: Array[Vector3] = [
	Vector3(-2.0, 0.0, 12.0),
	Vector3(-14.0, -0.68, 11.5),
	Vector3(-22.0, -1.58, 11.5),
	Vector3(-25.0, -1.29, 11.5),
	Vector3(-27.5, 0.34, 11.25),
]
const HIGH_FORD: Array[Vector3] = [
	Vector3(-2.0, 0.0, 12.0),
	Vector3(-13.0, -0.6, 9.75),
	Vector3(-18.5, -1.24, 5.0),
	Vector3(-22.0, -1.57, 3.8),
	Vector3(-24.0, -0.85, 3.75),
	Vector3(-27.0, 0.56, 3.75),
]
## The deepest corner of the first.
const MIDDLE := 2
## The ford is open up to here (m), and the raft floats from a little lower: barrels and planks
## (design/levels/narrows/maree.md).
const FORD_CLOSES := -0.42
const RAFT_FLOATS := -0.45
## The floors of the cellar and of the hold, and points over them.
const ROOMS: Dictionary[String, Array] = {
	"cantina": [Vector3(11.0, 1.8, -54.0), Vector3(11.0, 1.8, -59.0), Vector3(9.0, 1.8, -61.0)],
	"stiva": [Vector3(-42.5, 1.8, -21.2), Vector3(-42.5, 1.8, -17.0), Vector3(-44.1, 1.8, -29.1)],
}
const LONGEST := 1800
const REACHED := 0.4
## Ticks without a step forward before she jumps, and between two presses.
const HELD := 12
const PRESS_EVERY := 9

var _level: NarrowsZone


func before() -> void:
	_level = LEVEL.instantiate()
	add_child(_level)
	await PhysicsTicks.run(self, 20)


func after() -> void:
	_level.free()


func before_test() -> void:
	_level.tide.active = true
	_level.show_light(NOON)


func _sea() -> HarbourSea:
	return _level.get_node("Sea")


## She goes the way of the ford with the stick all the way forward, and jumps where a rock holds
## her, as the player does.
func _ford(ford: Array[Vector3], back: bool) -> Dictionary:
	var wren := _level.player
	wren.read_device_input = false
	wren.input.move = Vector2.ZERO
	var corners: Array[Vector3] = ford.duplicate()
	if back:
		corners.reverse()
	_level._put(corners[0] + Vector3.UP * 0.2, 0.0)
	await PhysicsTicks.run(self, 20)
	var deepest := -INF
	var next := 1
	var nearest := INF
	var held := 0
	for tick in LONGEST:
		var way: Vector3 = (corners[next] - wren.global_position) * Vector3(1.0, 0.0, 1.0)
		if way.length() < REACHED:
			next += 1
			nearest = INF
			if next == corners.size():
				break
			continue
		wren.camera_rig.yaw = MovementMath.yaw_of(way)
		wren.input.move = Vector2(0.0, -1.0)
		held = 0 if way.length() < nearest - 0.02 else held + 1
		nearest = minf(nearest, way.length())
		wren.input.jump_pressed = held > HELD and held % PRESS_EVERY == 0
		await get_tree().physics_frame
		deepest = maxf(deepest, _sea().level - wren.global_position.y)
	wren.input.move = Vector2.ZERO
	var fault := "" if next == corners.size() else "ferma in %s" % wren.global_position
	return {"fault": fault, "deepest": deepest}


func test_without_the_tide_the_sea_is_the_one_of_always() -> void:
	_level.tide.active = false
	for light: String in [NOON, DUSK]:
		_level.show_light(light)
		assert_float(_sea().level).is_equal_approx(TODAY, 0.0001)


func test_at_the_ebb_she_walks_to_the_wreck_and_back() -> void:
	for back: bool in [false, true]:
		var went := await _ford(FORD, back)
		assert_str(went["fault"]).is_empty()
		assert_float(went["deepest"]).is_less(0.4)


func test_the_ford_stays_open_until_the_raft_floats() -> void:
	assert_float(RAFT_FLOATS).is_less(FORD_CLOSES)
	_sea().level = FORD_CLOSES
	var went := await _ford(HIGH_FORD, false)
	assert_str(went["fault"]).is_empty()
	assert_float(went["deepest"]).is_less(NarrowsPorto.DROWNS)


func test_at_full_water_the_raft_takes_her_across() -> void:
	_level.show_light(DUSK)
	var raft := _level.carriers[1]
	var wren := _level.player
	wren.read_device_input = false
	wren.input.move = Vector2.ZERO
	# The raft comes up with the sea first, and its two stops with it.
	await PhysicsTicks.run(self, 5)
	var leaves_near := raft.place().distance_to(raft.near) < 1.0
	var left := INF
	_level._put(raft.place(), 0.0)
	await PhysicsTicks.run(self, 20)
	wren.input.interact_held = true
	for tick in LONGEST:
		await get_tree().physics_frame
		left = raft.place().distance_to(raft.far if leaves_near else raft.near)
		if not raft.is_moving() and left < 0.1:
			break
	wren.input.interact_held = false
	assert_float(left).is_less(0.1)
	assert_float(raft.height()).is_greater(_sea().level)
	assert_bool(raft.carries(wren.global_position)).is_true()


func test_cellar_and_hold_stay_dry_at_full_water() -> void:
	_level.show_light(DUSK)
	var sea := _sea()
	var space := _level.get_world_3d().direct_space_state
	for room: String in ROOMS:
		for at: Vector3 in ROOMS[room]:
			var hit := space.intersect_ray(
				PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 3.0, 1)
			)
			assert_bool(hit.is_empty()).override_failure_message(room).is_false()
			var floor_y: float = hit["position"].y
			assert_float(floor_y).override_failure_message(room).is_greater(sea.level + 0.1)


func test_no_place_puts_her_under_the_sea() -> void:
	for light: String in [NOON, DUSK]:
		_level.show_light(light)
		for place: String in _level.data["luoghi"]:
			_level.go_to(place)
			var depth := _sea().level - _level.player.global_position.y
			(
				assert_float(depth)
				. override_failure_message("%s, %s: %.2f m d'acqua" % [light, place, depth])
				. is_less(NarrowsPorto.WET_FEET)
			)
	_level.go_to(_level.start_place)
	assert_float(_level.player.global_position.y).is_greater(_sea().level)


## The sea comes back while she is in the middle of the ford: she is put on dry ground, not where
## she last stood firm, that is deep under water by now.
func test_the_flood_takes_her_back_to_dry_ground() -> void:
	var wren := _level.player
	wren.read_device_input = false
	wren.input.move = Vector2.ZERO
	_level._put(FORD[MIDDLE] + Vector3.UP * 0.1, 0.0)
	await PhysicsTicks.run(self, 30)
	assert_float(wren.global_position.y).is_less(-1.0)
	_level.show_light(DUSK)
	await PhysicsTicks.run(self, 30)
	assert_float(wren.global_position.y).is_greater(_sea().level)
	assert_float(wren.spawn_point.origin.y).is_greater(_sea().level)


func test_the_waves_are_heard_where_the_sea_is() -> void:
	_level.show_light(DUSK)
	for crash: Dictionary in _level.audio._breaks:
		assert_float(crash["spot"].position.y).is_equal_approx(_sea().level, 0.001)
	_level.show_light(NOON)
	assert_int(_level.audio._breaks.size()).is_greater(0)
	for crash: Dictionary in _level.audio._breaks:
		assert_float(crash["spot"].position.y).is_equal_approx(_sea().level, 0.001)
		assert_float(_sea().level - _sea().sea_at(crash["at"]).a).is_greater(0.0)
