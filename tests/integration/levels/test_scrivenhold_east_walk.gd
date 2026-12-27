extends GdUnitTestSuite
## The real Wren goes round the east of Scrivenhold on foot: from the clock garden down the stairs
## behind the tower, and through the archway to the lane of the walls and its stairs
## (`east_row` in design/levels/scrivenhold/gen_city.py).

const SCENE := "res://src/levels/scrivenhold/scrivenhold_world.tscn"
const COURT := 1.6
const GARDEN := 5.2
const ARRIVED := 0.5
const TICKS := 900
const HEIGHT_SLACK := 0.4
## From the garden to the court behind the market.
const TOWER_STAIRS: Array[Vector2] = [
	Vector2(63.5, 43.0),
	Vector2(65.0, 46.0),
	Vector2(65.0, 52.6),
	Vector2(66.0, 54.0),
	Vector2(66.0, 64.0)
]
## From the garden through the archway, along the walls and down.
const WALL_LANE: Array[Vector2] = [
	Vector2(71.0, 36.0), Vector2(81.5, 36.0), Vector2(82.5, 45.0), Vector2(82.5, 57.0)
]

var _world: Node3D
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
	_wren = _world.get("player") as Player
	_wren.read_device_input = false
	await PhysicsTicks.run(self, 60)


func test_stairs_behind_the_clock_tower_both_ways() -> void:
	await _there_and_back(TOWER_STAIRS)


func test_archway_and_stairs_of_the_wall_lane_both_ways() -> void:
	await _there_and_back(WALL_LANE)


func _there_and_back(way: Array[Vector2]) -> void:
	_wren.velocity = Vector3.ZERO
	_wren.global_position = Vector3(way[0].x, GARDEN + 0.1, way[0].y)
	await PhysicsTicks.run(self, 30)
	await _follow(way)
	assert_float(_wren.global_position.y).is_equal_approx(COURT, HEIGHT_SLACK)
	var back := way.duplicate()
	back.reverse()
	await _follow(back)
	assert_float(_wren.global_position.y).is_equal_approx(GARDEN, HEIGHT_SLACK)


func _follow(way: Array[Vector2]) -> void:
	for target in way:
		var reached := false
		for i in TICKS:
			var to := target - Vector2(_wren.global_position.x, _wren.global_position.z)
			if to.length() < ARRIVED:
				reached = true
				break
			_wren.camera_rig.yaw = MovementMath.yaw_of(Vector3(to.x, 0.0, to.y))
			_wren.input.move = Vector2(0, -1)
			await PhysicsTicks.run(self, 1)
		_wren.input.move = Vector2.ZERO
		(
			assert_bool(reached)
			. override_failure_message(
				"Stopped at %s on the way to %s" % [_wren.global_position, target]
			)
			. is_true()
		)
		if not reached:
			return
