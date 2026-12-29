extends GdUnitTestSuite
## Vault and ledge climb against ground that rises past the obstacle. The ground
## is a height map, hollow underneath like the terrain of the lands, so a ray
## starting below it hits nothing.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"
const START := Vector3(-25.0, 0.1, 20.0)
## Cells of the height map: it spans x START.x -3..3 and z 6..20.
const WIDTH := 7
const DEPTH := 15
const FIRST_Z := 6

var _runner: GdUnitSceneRunner
var _player: Player
var _states: Array[Player.State] = []
var _heights: Callable


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_player.stats = _player.stats.duplicate()
	_player.camera_rig.yaw = 0.0
	_player.global_position = START
	_player.visual.rotation.y = 0.0
	_states.clear()
	_player.state_changed.connect(func(s: Player.State) -> void: _states.append(s))
	await PhysicsTicks.run(self, 10)


func _ground(heights: Callable) -> void:
	_heights = heights
	var map := HeightMapShape3D.new()
	map.map_width = WIDTH
	map.map_depth = DEPTH
	var data := PackedFloat32Array()
	for row in DEPTH:
		for column in WIDTH:
			data.append(heights.call(float(FIRST_Z + row)))
	map.map_data = data
	_add_body(map, Vector3(START.x, 0.0, FIRST_Z + (DEPTH - 1) * 0.5))


func _add_body(shape: Shape3D, at: Vector3) -> void:
	var body := StaticBody3D.new()
	var collision := CollisionShape3D.new()
	collision.shape = shape
	body.add_child(collision)
	_runner.scene().add_child(body)
	body.global_position = at


func _wall(height: float, face_z: float) -> void:
	var box := BoxShape3D.new()
	box.size = Vector3(3.0, height, 0.4)
	_add_body(box, Vector3(START.x, height * 0.5, face_z - 0.2))


## Height of the height map under [param z], linear between its rows.
func _ground_at(z: float) -> float:
	var row := floorf(z)
	return lerpf(_heights.call(row), _heights.call(row + 1.0), z - row)


func test_no_vault_into_a_slope_rising_past_the_obstacle() -> void:
	_ground(func(z: float) -> float: return clampf((16.2 - z) * 1.5, -0.05, 6.0))
	_wall(1.0, 16.2)
	_player.input.sprint = true
	_player.input.move = Vector2(0, -1)
	var lowest := INF
	for i in 90:
		await PhysicsTicks.run(self, 1)
		if _player.state == Player.State.MOVE:
			var z := _player.global_position.z
			lowest = minf(lowest, _player.global_position.y - _ground_at(z))
	assert_float(lowest).is_greater(-0.2)
	assert_bool(_states.has(Player.State.VAULT)).is_false()


func test_a_ledge_climb_never_ends_under_rising_ground() -> void:
	_ground(func(z: float) -> float: return clampf((18.0 - z) * 4.0, -0.05, 4.0))
	_wall(1.8, 18.0)
	_player.global_position = Vector3(START.x, 0.1, 18.8)
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 20)
	_player.input.jump_pressed = true
	var lowest := INF
	for i in 180:
		await PhysicsTicks.run(self, 1)
		if _player.state == Player.State.MOVE:
			var z := _player.global_position.z
			lowest = minf(lowest, _player.global_position.y - _ground_at(z))
	assert_float(lowest).is_greater(-0.2)


func test_a_deep_wall_is_cleared_to_its_far_side() -> void:
	var box := BoxShape3D.new()
	box.size = Vector3(3.0, 0.6, 0.9)
	_add_body(box, START + Vector3(0, 0.2, -4.0))
	_player.input.sprint = true
	_player.input.move = Vector2(0, -1)
	for i in 120:
		await PhysicsTicks.run(self, 1)
		if _states.has(Player.State.VAULT) and _player.state == Player.State.MOVE:
			break
	assert_bool(_states.has(Player.State.VAULT)).is_true()
	assert_float(_player.global_position.z).is_less(START.z - 4.7)
	assert_float(_player.global_position.y).is_less(0.3)
