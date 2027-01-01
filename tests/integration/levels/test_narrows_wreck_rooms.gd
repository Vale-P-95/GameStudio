extends GdUnitTestSuite
## Wren walks between the furniture of the hold and of the cabin of the wreck (narrows_zone), from
## one end to the other: nothing holds her up, and the camera never ends up against her back.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const REACHED := 0.3
const HEIGHT_SLACK := 0.4
## The shortest the camera arm may get between the furniture (m).
const ROOM_FOR_CAMERA := 1.0
const LEFT_BEHIND := 1.5
const PATIENCE := 240
const SETTLE := 40

var _level: NarrowsZone


func before() -> void:
	_level = LEVEL.instantiate()
	_level.with_player = false
	add_child(_level)
	await PhysicsTicks.run(self, 2)


func after() -> void:
	_level.free()


func test_the_hold_leaves_her_and_the_camera_through() -> void:
	await _walk("stiva")


func test_the_cabin_leaves_her_and_the_camera_through() -> void:
	await _walk("cabina")


func _walk(room: String) -> void:
	var road: Array = _level.data["giro_degli_interni"][room]
	var wren: Player = PLAYER.instantiate()
	wren.read_device_input = false
	wren.position = NarrowsPorto.point_of(road[0]) + Vector3.UP * 0.1
	_level.add_child(wren)
	NarrowsPorto.welcome(wren)
	await PhysicsTicks.run(self, 20)
	for i in range(1, road.size()):
		var goal := NarrowsPorto.point_of(road[i])
		var title := "%s, tappa %d" % [room, i]
		var shortest := await _go(wren, goal)
		var left := (goal - wren.global_position) * Vector3(1.0, 0.0, 1.0)
		(
			assert_float(left.length())
			. override_failure_message("%s: ferma in %s" % [title, wren.global_position])
			. is_less(REACHED * 2.0)
		)
		(
			assert_float(absf(goal.y - wren.global_position.y))
			. override_failure_message(title + ", altezza")
			. is_less(HEIGHT_SLACK)
		)
		assert_float(shortest).override_failure_message("%s, telecamera" % title).is_greater(
			ROOM_FOR_CAMERA
		)
	wren.free()


## Walks her to the goal and gives back the shortest the camera arm has been on the way. With a wall
## at her back the arm is short by right: it counts from when she has left the corner behind.
func _go(wren: Player, goal: Vector3) -> float:
	var shortest := INF
	var from := wren.global_position
	# She looks where she is going before she starts: a player turns the view, it does not jump.
	wren.camera_rig.yaw = MovementMath.yaw_of((goal - from) * Vector3(1.0, 0.0, 1.0))
	await PhysicsTicks.run(self, SETTLE)
	for tick in PATIENCE:
		var way := (goal - wren.global_position) * Vector3(1.0, 0.0, 1.0)
		if way.length() < REACHED and wren.is_on_floor():
			break
		wren.camera_rig.yaw = MovementMath.yaw_of(way)
		wren.input.move = Vector2(0.0, -minf(1.0, way.length()))
		await get_tree().physics_frame
		if wren.global_position.distance_to(from) > LEFT_BEHIND:
			shortest = minf(shortest, wren.camera_rig._arm.length)
	wren.input.move = Vector2.ZERO
	await PhysicsTicks.run(self, 12)
	return shortest
