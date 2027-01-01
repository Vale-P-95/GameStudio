extends GdUnitTestSuite
## On the reef of the wreck, higher than the beach, Wren's boots mark the sand between the rocks
## and not the rock.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const SOUNDS := "res://src/levels/narrows_porto/data/porto_suoni.json"
## How far she goes (m), and the ticks she has to get there.
const WAY := 3.2
const TICKS := 110

var _level: NarrowsZone


func before() -> void:
	_level = auto_free(LEVEL.instantiate())
	_level.with_player = false
	add_child(_level)
	var said: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SOUNDS))
	var floors := HarbourFloors.new(_level.data["pezzi"], said["passi"])
	_sand().floor_at = func(at: Vector3) -> String:
		return floors.under(_level.get_world_3d().direct_space_state, at, NarrowsPorto.WORLD_LAYER)


func test_sand_between_the_rocks_keeps_her_prints() -> void:
	assert_int(await _prints_from(Vector3(-32.9, 0.6, -6.8))).is_greater(1)


func test_bare_rock_keeps_none() -> void:
	assert_int(await _prints_from(Vector3(-42.7, 0.6, -8.7))).is_equal(0)


## How many prints she leaves walking east from `at`.
func _prints_from(at: Vector3) -> int:
	var wren: Player = PLAYER.instantiate()
	wren.read_device_input = false
	wren.position = at
	_level.add_child(wren)
	NarrowsPorto.welcome(wren)
	await PhysicsTicks.run(self, 20)
	var before_it := _sand().prints_left()
	_sand().walker = wren
	for _tick in TICKS:
		if wren.global_position.distance_to(at) > WAY:
			break
		wren.camera_rig.yaw = MovementMath.yaw_of(Vector3.RIGHT)
		wren.input.move = Vector2(0.0, -1.0)
		await PhysicsTicks.run(self, 1)
	var left := _sand().prints_left() - before_it
	_sand().walker = null
	assert_float(wren.global_position.distance_to(at)).is_greater(WAY * 0.8)
	wren.free()
	return left


func _sand() -> HarbourSand:
	return _level.get_node("Sand")
