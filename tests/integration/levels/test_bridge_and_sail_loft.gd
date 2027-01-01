extends GdUnitTestSuite
## Wren crosses the finished rope bridge in the middle and close to both hand ropes, there and back,
## and goes all the way round the sail loft: what was added for the eye never stops her.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const REACHED := 0.35
const STUCK_TICKS := 90
const DECK := 23.0
const YARD := 17.0
## From the yard of the inn to the headland, at three distances from the ropes.
const LANES: PackedFloat32Array = [-51.6, -52.0, -52.4]
## Round the loft: in front of the shutters, past the sail, behind under the beam of
## the sacks, and by the door.
const ROUND: PackedVector2Array = [
	Vector2(25.2, -35.1),
	Vector2(9.2, -35.1),
	Vector2(9.0, -38.4),
	Vector2(9.0, -42.9),
	Vector2(15.6, -43.8),
	Vector2(20.4, -43.8),
	Vector2(25.2, -42.9),
	Vector2(25.0, -39.0),
	Vector2(25.2, -35.1),
]

var _level: NarrowsZone


func before() -> void:
	_level = LEVEL.instantiate()
	_level.with_player = false
	add_child(_level)


func after() -> void:
	_level.free()


func test_the_bridge_carries_her_there_and_back() -> void:
	for lane in LANES:
		var way: PackedVector2Array = [
			Vector2(4.2, -52.0), Vector2(0.5, lane), Vector2(-13.0, lane)
		]
		way.append(Vector2(-16.2, -52.0))
		assert_str(await _walk(way, DECK)).is_empty()
		way.reverse()
		assert_str(await _walk(way, DECK)).is_empty()


func test_she_goes_all_the_way_round_the_loft() -> void:
	var way := ROUND.duplicate()
	assert_str(await _walk(way, YARD)).is_empty()
	way.reverse()
	assert_str(await _walk(way, YARD)).is_empty()


## What stopped her, or nothing.
func _walk(way: PackedVector2Array, height: float) -> String:
	var wren: Player = PLAYER.instantiate()
	wren.read_device_input = false
	wren.position = Vector3(way[0].x, height + 0.1, way[0].y)
	_level.add_child(wren)
	NarrowsPorto.welcome(wren)
	await PhysicsTicks.run(self, 20)
	var fault := ""
	for corner in way.slice(1):
		var nearest := INF
		var still := 0
		while fault == "":
			var at := Vector2(wren.global_position.x, wren.global_position.z)
			var left := at.distance_to(corner)
			if left < REACHED:
				break
			still = 0 if left < nearest - 0.02 else still + 1
			nearest = minf(nearest, left)
			if still > STUCK_TICKS:
				fault = "ferma in %s, andando a %s" % [wren.global_position, corner]
			elif wren.state != Player.State.MOVE:
				fault = "mossa %s" % Player.State.keys()[wren.state]
			elif wren.global_position.y < height - 0.8:
				fault = "caduta in %s" % wren.global_position
			wren.camera_rig.yaw = MovementMath.yaw_of(
				Vector3(corner.x - at.x, 0.0, corner.y - at.y)
			)
			wren.input.move = Vector2(0.0, -1.0)
			await get_tree().physics_frame
	wren.free()
	return fault
