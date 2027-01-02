extends GdUnitTestSuite
## Wren runs a course of walls, posts, a narrow lane, a low room and stairs while the view turns
## around, and the same eye that watches the camera in the lands (tools/godot/playtester) must see
## no jump, no shake, no camera in a wall. Guards the camera against coming back to its old ways.
##
## The full measure holds with `--fixed-fps 60` (the CI has a step for it): the frames of a loaded
## machine are long and uneven, and the same movement then takes bigger steps. In real time the
## suite still refuses the serious faults.

const PLAYER := preload("res://src/gameplay/player/player.tscn")
const CameraMeter := preload("res://tools/godot/playtester/camera_meter.gd")
const CameraGaze := preload("res://tools/godot/playtester/camera_gaze.gd")
const CameraFoe := preload("res://tools/godot/playtester/camera_foe.gd")
const CameraStation := preload("res://tools/godot/playtester/camera_station.gd")
const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const VisualIndex := preload("res://tools/godot/playtester/visual_index.gd")

var _place: Node3D
var _wren: Player
var _book: FindingBook
var _meter: CameraMeter
var _gaze: CameraGaze
## Every frame so far lasted 1/60 s.
var _is_even := true


func _process(delta: float) -> void:
	_is_even = _is_even and is_equal_approx(delta, 1.0 / 60.0)


func before_test() -> void:
	_place = auto_free(Node3D.new())
	add_child(_place)
	_box(Vector3(0.0, -0.5, 0.0), Vector3(120.0, 1.0, 120.0))
	_wren = PLAYER.instantiate()
	_place.add_child(_wren)
	_wren.read_device_input = false
	_is_even = true
	_gaze = CameraGaze.new()


## A solid block that is also drawn, so the eye can tell whether the camera is in it.
func _box(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var solid := BoxShape3D.new()
	solid.size = size
	shape.shape = solid
	body.add_child(shape)
	var drawn := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	drawn.mesh = mesh
	body.add_child(drawn)
	body.position = at
	_place.add_child(body)


func _run(line: Array[Vector3], phase: String) -> Dictionary:
	var index := VisualIndex.new()
	index.build(_place, [_wren])
	_book = FindingBook.new()
	_meter = CameraMeter.new(_wren, _book, index)
	_place.add_child(_meter)
	_wren.global_position = line[0] + Vector3.UP * 0.05
	_wren.input.move = Vector2.ZERO
	_wren.reset_physics_interpolation()
	_wren.camera_rig.yaw = MovementMath.yaw_of(line[1] - line[0])
	_wren.camera_rig.snap()
	await PhysicsTicks.run(self, 20)
	_meter.begin(phase, "course")
	for goal: Vector3 in line.slice(1):
		for i in 600:
			var way := (goal - _wren.global_position) * Vector3(1.0, 0.0, 1.0)
			if way.length() < 0.4:
				break
			var look := _gaze.next(MovementMath.yaw_of(way))
			_wren.camera_rig.yaw = look["yaw"]
			_wren.camera_rig.pitch = look["pitch"]
			var stick := way.normalized().rotated(Vector3.UP, -float(look["yaw"]))
			_wren.input.move = Vector2(stick.x, stick.z)
			await get_tree().physics_frame
	_wren.input.move = Vector2.ZERO
	assert_float(_wren.global_position.distance_to(line[-1])).is_less(1.5)
	_meter.finish()
	return _meter.totals[phase]


## `blink`: seconds the view may pass over her shoulder with no room at all, as when she goes
## through a door looking aside.
func _assert_calm(seen: Dictionary, blink := 0.0) -> void:
	var said := "\n".join(_book.ranked().map(func(f: Dictionary) -> String: return f["text"]))
	assert_int(seen["frames"]).is_greater(100)
	var pops: Array = seen["pops"]
	if not _is_even:
		blink += 0.5
		pops = [0, 0, pops[2]]
	assert_int(pops[1] + pops[2]).override_failure_message(said).is_equal(0)
	assert_int(seen.get("shakes", 0) if _is_even else 0).override_failure_message(said).is_equal(0)
	assert_float(seen.get("inside", 0.0)).override_failure_message(said).is_equal(0.0)
	assert_float(seen.get("lost", 0.0)).override_failure_message(said).is_less_equal(blink)
	assert_float(seen.get("body", 0.0)).override_failure_message(said).is_less_equal(blink)


func test_around_the_corners_of_a_house() -> void:
	_box(Vector3(0.0, 2.0, 0.0), Vector3(8.0, 4.0, 6.0))
	var seen := await _run(
		[
			Vector3(-10.0, 0.0, 4.2),
			Vector3(5.2, 0.0, 4.2),
			Vector3(5.2, 0.0, -4.2),
			Vector3(-5.2, 0.0, -4.2),
			Vector3(-5.2, 0.0, 6.0),
		],
		"house"
	)
	_assert_calm(seen)


func test_through_a_row_of_posts() -> void:
	for i in 8:
		_box(Vector3(i * 2.4 - 8.0, 1.5, 1.6), Vector3(0.25, 3.0, 0.25))
	var seen := await _run([Vector3(-12.0, 0.0, 0.0), Vector3(12.0, 0.0, 0.0)], "posts")
	_assert_calm(seen)
	if _is_even:
		assert_int(seen["pops"][0]).is_less_equal(2)


func test_along_the_racks_of_the_fish() -> void:
	for x: float in [-5.2, 0.0, 5.2]:
		for side: float in [-1.8, 1.8]:
			_box(Vector3(x + side, 0.95, 0.5), Vector3(0.12, 1.9, 0.12))
		for height: float in [0.94, 1.78]:
			_box(Vector3(x, height, 0.5), Vector3(3.72, 0.07, 0.08))
	var seen := await _run(
		[Vector3(-12.0, 0.0, 0.0), Vector3(12.0, 0.0, 0.0), Vector3(-12.0, 0.0, 0.0)], "racks"
	)
	_assert_calm(seen)


func test_along_a_narrow_lane_and_around_its_bend() -> void:
	_box(Vector3(0.0, 2.0, -1.4), Vector3(16.0, 4.0, 1.0))
	_box(Vector3(-1.4, 2.0, 1.4), Vector3(13.2, 4.0, 1.0))
	_box(Vector3(8.4, 2.0, 5.0), Vector3(1.0, 4.0, 14.0))
	_box(Vector3(4.7, 2.0, 7.0), Vector3(1.0, 4.0, 10.2))
	var seen := await _run(
		[Vector3(-12.0, 0.0, 0.0), Vector3(6.6, 0.0, 0.0), Vector3(6.6, 0.0, 14.0)], "lane"
	)
	_assert_calm(seen)


func test_into_a_low_room_and_out_again() -> void:
	_box(Vector3(0.0, 2.7, 0.0), Vector3(5.0, 0.4, 5.0))
	_box(Vector3(0.0, 1.25, -2.4), Vector3(5.0, 2.5, 0.2))
	_box(Vector3(-2.4, 1.25, 0.0), Vector3(0.2, 2.5, 5.0))
	_box(Vector3(2.4, 1.25, 0.0), Vector3(0.2, 2.5, 5.0))
	_box(Vector3(-1.5, 1.25, 2.4), Vector3(2.0, 2.5, 0.2))
	_box(Vector3(1.5, 1.25, 2.4), Vector3(2.0, 2.5, 0.2))
	var seen := await _run(
		[
			Vector3(0.0, 0.0, 9.0),
			Vector3(0.0, 0.0, 0.0),
			Vector3(1.4, 0.0, -1.4),
			Vector3(-1.4, 0.0, -1.4),
			Vector3(0.0, 0.0, 0.0),
			Vector3(0.0, 0.0, 9.0),
		],
		"room"
	)
	_assert_calm(seen, 0.25)


func test_up_the_stairs_the_view_does_not_shake() -> void:
	for i in 14:
		_box(Vector3(0.0, 0.1 * (i + 1), -0.4 * i), Vector3(3.0, 0.2 * (i + 1), 0.41))
	_box(Vector3(0.0, 1.4, -7.8), Vector3(3.0, 2.8, 5.2))
	var seen := await _run([Vector3(0.0, 0.0, 4.0), Vector3(0.0, 2.8, -8.0)], "stairs")
	_assert_calm(seen)
	if _is_even:
		assert_int(seen.get("jolts", 0)).is_equal(0)


## A stand-in foe goes round her, near and far, while she sidesteps with the view locked on it.
func _fight() -> Dictionary:
	var index := VisualIndex.new()
	index.build(_place, [_wren])
	_book = FindingBook.new()
	_meter = CameraMeter.new(_wren, _book, index)
	_place.add_child(_meter)
	await PhysicsTicks.run(self, 20)
	await CameraStation.new(_wren, _meter).play("fight", "course")
	return _meter.totals["combattimento"]


func test_the_foe_she_is_locked_on_does_not_stand_behind_her() -> void:
	var seen := await _fight()
	_assert_calm(seen)
	assert_float(seen.get("foe_out", 0.0)).is_less_equal(0.0 if _is_even else 0.3)
	# In the 7 s of the round only the closest pass, at arm's length, may cross her.
	assert_float(seen.get("foe_wren", 0.0)).is_less(0.8 if _is_even else 1.6)


func test_a_fight_with_a_wall_at_her_back_stays_calm() -> void:
	_box(Vector3(0.0, 2.0, 1.6), Vector3(16.0, 4.0, 1.0))
	var seen := await _fight()
	_assert_calm(seen)
	assert_float(seen.get("foe_out", 0.0)).is_less(0.3)


func test_out_of_a_low_room_the_view_is_at_once_at_her_height() -> void:
	var rig := _wren.camera_rig
	rig.shelter_blend = 1.0
	rig.set(&"_shelter_ceiling", -100.0)
	rig.snap()
	await PhysicsTicks.run(self, 2)
	assert_float(rig.pcam.follow_offset.y).is_equal_approx(1.5, 0.1)


func test_looking_up_beside_the_water_the_lens_stays_out_of_it() -> void:
	var rig := _wren.camera_rig
	rig.water = func(at: Vector3) -> float: return 0.6 if at.z > 1.0 else NAN
	rig.pitch = deg_to_rad(35.0)
	rig.snap()
	await PhysicsTicks.run(self, 30)
	assert_float(get_viewport().get_camera_3d().global_position.y).is_greater(0.6)
	# Looking down again answers at once: no travel hidden by the limit.
	rig.call(&"_turn", Vector2(0.0, 0.1))
	assert_float(rig.pitch).is_less(deg_to_rad(25.0))
