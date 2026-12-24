extends GdUnitTestSuite
## The real Wren moves through the granary yard of Hollow Plains: ladders, decks, walkway, the
## round granary door, the rotten board of the loft and the cellar hatch
## (src/levels/hollow_plains/data/zones/granai.json, tools/blender/hollow_plains_granai.py).

const SCENE := "res://src/levels/hollow_plains/hollow_plains_world.tscn"
const WEST_A := Vector2(-136.0, 292.0)
const WEST_B := Vector2(-136.0, 282.5)
const ROUND := Vector2(-126.5, 272.0)
const MILL := Vector2(-132.0, 307.0)
const LOFT := Vector2(-113.0, 314.0)
const HATCH := Vector2(-111.0, 283.0)
## The west granaries and their walkway stand at this height plus their deck (m).
const WEST_BASE := 20.36
const GRANARY_DECK := 2.2
const WALKWAY_X := -133.55
const BOARD := Vector3(-111.145, 22.48, 314.1)
const CAPSULE_RADIUS := 0.35
## How far from a ladder the walk towards it starts (m).
const APPROACH := 1.3
const CLIMB_TICKS := 480
const HEIGHT_SLACK := 0.15

var _world: HollowPlainsWorld
var _wren: Player


func before() -> void:
	_world = auto_free((load(SCENE) as PackedScene).instantiate())
	add_child(_world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	for box in get_tree().get_nodes_in_group("creature_placeholder"):
		box.queue_free()
	_wren = _world.player as Player
	_wren.read_device_input = false
	await PhysicsTicks.run(self, 60)


func before_test() -> void:
	_wren.input.move = Vector2.ZERO
	_wren.input.walking = false


func test_wren_capsule_is_the_size_this_suite_assumes() -> void:
	var capsule := _wren.body_shape.shape as CapsuleShape3D
	assert_float(capsule.radius).is_equal_approx(CAPSULE_RADIUS, 0.001)


func test_ladder_of_the_west_granary_south() -> void:
	await _climb(WEST_A)


func test_ladder_of_the_west_granary_north() -> void:
	await _climb(WEST_B)


func test_ladder_of_the_round_granary() -> void:
	await _climb(ROUND)


func test_ladder_of_the_mill() -> void:
	await _climb(MILL)


func test_ladder_of_the_loft() -> void:
	await _climb(LOFT)


func test_walkway_floor_has_no_gap() -> void:
	await _put(Vector3(WALKWAY_X, WEST_BASE + GRANARY_DECK + 0.05, 287.25))
	var deck := WEST_BASE + GRANARY_DECK
	var holes: Array[String] = []
	var z := WEST_B.y
	while z <= WEST_A.y:
		var y := _floor_under(Vector3(WALKWAY_X, deck + 0.5, z))
		if is_nan(y) or absf(y - deck) > 0.05:
			holes.append("z %.2f floor %.2f" % [z, y])
		z += 0.05
	(
		assert_array(holes)
		. override_failure_message("Deck %.2f at x %.2f: %s" % [deck, WALKWAY_X, str(holes)])
		. is_empty()
	)


func test_wren_crosses_the_walkway_both_ways() -> void:
	var deck := WEST_BASE + GRANARY_DECK
	await _put(Vector3(WALKWAY_X, deck + 0.05, WEST_A.y - 0.8))
	_wren.input.walking = true
	var lowest := INF
	for z: float in [WEST_B.y + 0.8, WEST_A.y - 0.8]:
		var target := Vector2(WALKWAY_X, z)
		var reached := await _walk_to(target)
		(
			assert_bool(reached)
			. override_failure_message(
				"Stopped at %s on the way to %s" % [_wren.global_position, target]
			)
			. is_true()
		)
		lowest = minf(lowest, _wren.global_position.y)
	assert_float(lowest).is_greater(deck - HEIGHT_SLACK)


func test_round_granary_door_lets_wren_in_and_out() -> void:
	var ladder := _ladder_near(ROUND)
	await _put(ladder.exit + Vector3.UP * 0.05)
	_wren.input.walking = true
	var deck := ladder.top.y
	var inside := await _walk_to(ROUND)
	(
		assert_bool(inside)
		. override_failure_message(
			"Door blocks: Wren at %s, going to %s" % [_wren.global_position, ROUND]
		)
		. is_true()
	)
	assert_float(_wren.global_position.y).is_equal_approx(deck, HEIGHT_SLACK)
	var out := Vector2(ladder.exit.x, ladder.exit.z)
	var left := await _walk_to(out)
	(
		assert_bool(left)
		. override_failure_message("Cannot leave: Wren at %s" % _wren.global_position)
		. is_true()
	)


func test_rotten_board_gives_way_under_wren() -> void:
	var board := _world.find_child("RottenBoard_0", true, false) as RottenBoard
	assert_object(board).is_not_null()
	assert_vector(board.global_position).is_equal_approx(BOARD, Vector3.ONE * 0.05)
	var ladder := _ladder_near(LOFT)
	await _put(ladder.exit + Vector3.UP * 0.05)
	var loft_floor := _wren.global_position.y
	(
		assert_float(loft_floor)
		. override_failure_message(
			"Loft floor under the ladder exit %.2f, board top %.2f" % [loft_floor, BOARD.y]
		)
		. is_equal_approx(BOARD.y, HEIGHT_SLACK)
	)
	_wren.input.walking = true
	var target := Vector2(BOARD.x, BOARD.z)
	var broke := false
	for i in 300:
		_steer(target)
		if Vector2(_wren.global_position.x, _wren.global_position.z).distance_to(target) < 0.15:
			_wren.input.move = Vector2.ZERO
		await PhysicsTicks.run(self, 1)
		broke = broke or board.broken
		if broke and _wren.global_position.y < BOARD.y - 1.5:
			break
	_wren.input.move = Vector2.ZERO
	(
		assert_bool(broke)
		. override_failure_message("Board never broke, Wren at %s" % _wren.global_position)
		. is_true()
	)
	await PhysicsTicks.run(self, 60)
	(
		assert_float(_wren.global_position.y)
		. override_failure_message(
			"Wren did not drop to the ground floor: %s" % _wren.global_position
		)
		. is_less(BOARD.y - 1.8)
	)


func test_hatch_offers_its_room() -> void:
	var way: Area3D = null
	for node in get_tree().get_nodes_in_group(&"way_in"):
		var area := node as Area3D
		var at := Vector2(area.global_position.x, area.global_position.z)
		if at.distance_to(HATCH) < 4.0:
			way = area
	(
		assert_object(way)
		. override_failure_message("No way in within 4 m of the hatch %s" % HATCH)
		. is_not_null()
	)
	if way == null:
		return
	var front := (way.get_parent() as Node3D).global_basis.z
	var door := Vector2(way.global_position.x, way.global_position.z)
	var start := door + Vector2(front.x, front.z).normalized() * 2.0
	await _put(Vector3(start.x, _world.height_at(start.x, start.y) + 0.1, start.y))
	_wren.input.walking = true
	for i in 240:
		if _world.visits.offered() != &"":
			break
		_steer(door)
		await PhysicsTicks.run(self, 1)
	_wren.input.move = Vector2.ZERO
	(
		assert_str(String(_world.visits.offered()))
		. override_failure_message(
			"Hatch offers nothing: Wren %s, way %s" % [_wren.global_position, way.global_position]
		)
		. is_equal("barn_cellar")
	)
	if _world.visits.offered() == &"":
		return
	_world.visits.fade_time = 0.0
	await _world.visits.use_door()
	assert_str(String(_world.visits.current_room)).is_equal("barn_cellar")
	await PhysicsTicks.run(self, 30)
	assert_bool(_wren.is_on_floor()).is_true()
	_world.visits._return_outdoors()


## Walks at the ladder near `spot` from the ground, climbs it and stands on the floor it serves.
func _climb(spot: Vector2) -> void:
	var ladder := _ladder_near(spot)
	assert_object(ladder).is_not_null()
	if ladder == null:
		return
	var start := ladder.foot + ladder.normal * APPROACH
	var ground := _world.height_at(start.x, start.z)
	await _put(Vector3(start.x, maxf(ground, ladder.foot.y) + 0.1, start.z))
	var from := _wren.global_position
	var climbed := false
	for i in CLIMB_TICKS:
		var climbing := _wren.state == Player.State.CLIMB
		if climbed and not climbing and _wren.state != Player.State.LEDGE:
			break
		climbed = climbed or climbing
		_wren.camera_rig.yaw = MovementMath.yaw_of(-ladder.normal)
		_wren.input.move = Vector2(0, -1)
		# Stop pushing once off the top, or she walks on across the floor.
		if climbed and _wren.state == Player.State.LEDGE:
			_wren.input.move = Vector2.ZERO
		await PhysicsTicks.run(self, 1)
	_wren.input.move = Vector2.ZERO
	await PhysicsTicks.run(self, 90)
	var facts := (
		"ladder foot %s, deck y %.2f, terrain under the start %.2f, walk from %s, ends %s"
		% [ladder.foot, ladder.top.y, ground, from, _wren.global_position]
	)
	assert_bool(climbed).override_failure_message("Never grabbed: " + facts).is_true()
	(
		assert_float(_wren.global_position.y)
		. override_failure_message("Not on the floor it serves: " + facts)
		. is_equal_approx(ladder.top.y, HEIGHT_SLACK)
	)
	assert_bool(_wren.is_on_floor()).override_failure_message("Not held: " + facts).is_true()


func _ladder_near(spot: Vector2) -> KitLadder:
	var best: KitLadder = null
	var near := 6.0
	for node in get_tree().get_nodes_in_group(KitLadder.GROUP):
		var ladder := node as KitLadder
		var away := Vector2(ladder.top.x, ladder.top.z).distance_to(spot)
		if away < near:
			best = ladder
			near = away
	return best


func _put(at: Vector3) -> void:
	_wren.input.move = Vector2.ZERO
	_wren._set_state(Player.State.MOVE)
	_wren.global_position = at
	_wren.velocity = Vector3.ZERO
	_wren.reset_physics_interpolation()
	_wren.traversal.forget_fall()
	await PhysicsTicks.run(self, 30)


## Stick held towards `target` for the next tick.
func _steer(target: Vector2) -> void:
	var away := target - Vector2(_wren.global_position.x, _wren.global_position.z)
	_wren.camera_rig.yaw = MovementMath.yaw_of(Vector3(away.x, 0.0, away.y))
	_wren.input.move = Vector2(0, -1)


func _walk_to(target: Vector2, ticks := 600) -> bool:
	for i in ticks:
		if Vector2(_wren.global_position.x, _wren.global_position.z).distance_to(target) < 0.3:
			_wren.input.move = Vector2.ZERO
			await PhysicsTicks.run(self, 10)
			return true
		_steer(target)
		await PhysicsTicks.run(self, 1)
	_wren.input.move = Vector2.ZERO
	return false


## Height of the first floor under `from`, NAN when there is none within 3 m.
func _floor_under(from: Vector3) -> float:
	var query := PhysicsRayQueryParameters3D.create(
		from, from + Vector3.DOWN * 3.0, ObjectPlacer.LAYER_WORLD, [_wren.get_rid()]
	)
	var hit := _wren.get_world_3d().direct_space_state.intersect_ray(query)
	return (hit["position"] as Vector3).y if not hit.is_empty() else NAN
