extends GdUnitTestSuite
## The rooms behind the doors of Floe sit far under the sea level: the deadly water of the land
## must not reach them and send Wren back outside.

const SCENE := "res://src/levels/floe/floe_world.tscn"
## Well past FloeWorld.COLD_SECONDS.
const STAY_TICKS := 180

var _world: FloeWorld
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


func test_wren_stays_in_every_room_of_floe() -> void:
	var visits := _world.visits
	var seen := 0
	for way: Node in get_tree().get_nodes_in_group(&"way_in"):
		var room: StringName = way.get_meta(&"room")
		_wren.global_position = (way as Node3D).global_position - Vector3.UP
		await PhysicsTicks.run(self, 30)
		assert_str(String(visits.offered())).is_equal(String(room))
		await visits.use_door()
		await PhysicsTicks.run(self, STAY_TICKS)
		assert_str(String(visits.current_room)).is_equal(String(room))
		(
			assert_float(_wren.global_position.y)
			. override_failure_message("%s: Wren left the room" % room)
			. is_less(InteriorVisits.ROOM_DEPTH + InteriorVisits.LOST_HEIGHT)
		)
		visits._return_outdoors()
		seen += 1
	assert_int(seen).is_greater(0)
